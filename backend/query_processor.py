import json
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
import os
from dotenv import load_dotenv

load_dotenv()

class QueryIntent(BaseModel):
    """Parsed intent from user query"""
    intent_type: str = Field(description="Type of query: forecast, analysis, comparison, top_performers, trend, summary")
    metric: str = Field(default="revenue", description="Metric to analyze: revenue, profit, quantity")
    time_period: str = Field(default="6_months", description="Time period: 6_months, 1_year, 2_years, current_year, etc.")
    filters: Dict[str, Any] = Field(default_factory=dict, description="Filters like region, product, sales_rep, etc.")
    dimension: str = Field(default="", description="Dimension for analysis: region, product, sales_rep, product_category")
    aggregation: str = Field(default="sum", description="Aggregation type: sum, average, count")
    visualization_type: str = Field(default="line", description="Chart type: line, bar, pie, table")

class QueryProcessor:
    def __init__(self):
        """Initialize query processor with LLM"""
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")

        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0,
            api_key=api_key
        )

        self.parser = PydanticOutputParser(pydantic_object=QueryIntent)

        # Create prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert sales data analyst assistant. Parse user queries about sales data and extract structured information.

Available dimensions:
- region: Asia, Europe, America, Australia
- product: Laptop, Desktop, Tablet, Smartphone, Monitor, Keyboard, Mouse, Headphones, Webcam, Printer, Scanner, Router
- product_category: Computers, Mobile Devices, Accessories, Peripherals, Networking
- sales_rep: Various sales representatives

Available metrics:
- revenue: Total sales revenue
- profit: Profit amount
- quantity: Number of units sold

Intent types:
- forecast: User wants future predictions (e.g., "forecast next 6 months", "predict revenue")
- analysis: User wants current/historical analysis (e.g., "total sales this year")
- comparison: User wants to compare dimensions (e.g., "compare regions")
- top_performers: User wants rankings (e.g., "top sales rep", "best product")
- trend: User wants to see trends/patterns (e.g., "show trend", "seasonal patterns")
- summary: User wants overview (e.g., "summarize data", "give me an overview")

Time periods:
- 6_months: 6 months
- 1_year: 1 year
- 2_years: 2 years
- current_year: 2025
- last_year: 2024
- custom: any other period

Visualization types:
- line: For time series and trends
- bar: For comparisons and rankings
- pie: For distribution
- table: For detailed data

{format_instructions}"""),
            ("user", "{query}")
        ])

    def parse_query(self, query: str) -> QueryIntent:
        """Parse natural language query into structured intent"""
        try:
            # Format prompt with parser instructions
            formatted_prompt = self.prompt.format_messages(
                query=query,
                format_instructions=self.parser.get_format_instructions()
            )

            # Get LLM response
            response = self.llm.invoke(formatted_prompt)

            # Parse response
            intent = self.parser.parse(response.content)
            return intent

        except Exception as e:
            print(f"Error parsing query: {e}")
            # Return default intent
            return QueryIntent(
                intent_type="summary",
                metric="revenue",
                time_period="current_year"
            )

    def route_query(self, intent: QueryIntent) -> Dict[str, Any]:
        """Route parsed intent to appropriate function parameters"""
        routing = {
            'function': '',
            'parameters': {}
        }

        # Map time periods to periods in days
        time_mapping = {
            '6_months': 180,
            '1_year': 365,
            '2_years': 730,
            'current_year': 330,  # Rest of 2025
        }

        if intent.intent_type == 'forecast':
            routing['function'] = 'forecast'
            routing['parameters'] = {
                'filters': intent.filters,
                'metric': intent.metric,
                'months': time_mapping.get(intent.time_period, 180) // 30
            }

        elif intent.intent_type == 'top_performers':
            routing['function'] = 'get_top_performers'
            routing['parameters'] = {
                'by': intent.dimension or 'sales_rep',
                'metric': intent.metric,
                'top_n': 10
            }

        elif intent.intent_type == 'trend':
            routing['function'] = 'get_seasonal_trends'
            routing['parameters'] = {
                'metric': intent.metric,
                'group_by': 'month'
            }

        elif intent.intent_type == 'comparison':
            if intent.dimension:
                routing['function'] = 'get_sales_by_dimension'
                routing['parameters'] = {
                    'dimension': intent.dimension,
                    'metric': intent.metric,
                    'top_n': 10
                }
            else:
                routing['function'] = 'compare_dimensions'
                routing['parameters'] = {
                    'dimension1': 'region',
                    'dimension2': 'product_category',
                    'metric': intent.metric
                }

        elif intent.intent_type == 'analysis':
            if intent.time_period == 'current_year':
                routing['function'] = 'get_current_year_performance'
            else:
                routing['function'] = 'get_year_over_year_comparison'
            routing['parameters'] = {
                'metric': intent.metric
            }

        else:  # summary
            routing['function'] = 'get_data_summary'
            routing['parameters'] = {}

        routing['visualization'] = intent.visualization_type
        routing['intent'] = intent.dict()

        return routing

    def generate_response_text(self, query: str, intent: QueryIntent, data: Any) -> str:
        """Generate natural language response using LLM"""
        try:
            response_prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a helpful sales analyst assistant. Generate a clear, concise, natural language response based on the query and data provided.

Guidelines:
- Be conversational and friendly
- Use specific numbers and statistics from the data
- Highlight key insights
- Keep response under 200 words
- Format numbers with commas for readability
- If data shows a forecast, mention the time period"""),
                ("user", """Query: {query}

Intent: {intent}

Data: {data}

Generate a natural language response:""")
            ])

            formatted_prompt = response_prompt.format_messages(
                query=query,
                intent=json.dumps(intent.dict(), indent=2),
                data=json.dumps(data, indent=2, default=str)
            )

            response = self.llm.invoke(formatted_prompt)
            return response.content

        except Exception as e:
            print(f"Error generating response: {e}")
            return "I found some data for your query. Please check the visualization for details."

if __name__ == "__main__":
    # Test query processor
    processor = QueryProcessor()

    test_queries = [
        "What are the total sales this year?",
        "Show me forecast for next 6 months",
        "Who is the top performing sales rep?",
        "Which region has highest revenue?",
        "Show me seasonal trends"
    ]

    for query in test_queries:
        print(f"\nQuery: {query}")
        intent = processor.parse_query(query)
        print(f"Intent: {intent}")
        routing = processor.route_query(intent)
        print(f"Routing: {routing}")
