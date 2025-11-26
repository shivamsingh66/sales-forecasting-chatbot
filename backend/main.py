from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import pandas as pd
from datetime import datetime

try:
    from forecasting_engine import ForecastingEngine
except ImportError:
    from forecasting_engine_simple import ForecastingEngine
from query_processor import QueryProcessor
from visualization_generator import VisualizationGenerator

app = FastAPI(title="Sales Forecasting Chatbot API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
try:
    forecasting_engine = ForecastingEngine('../data/sales_data.csv')
    query_processor = QueryProcessor()
    viz_generator = VisualizationGenerator()
    print("All components initialized successfully")
except Exception as e:
    print(f"Error initializing components: {e}")
    forecasting_engine = None
    query_processor = None
    viz_generator = None

# Request/Response models
class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[list] = []

class ChatResponse(BaseModel):
    response: str
    visualization: Optional[Dict] = None
    data: Optional[Dict] = None
    intent: Optional[Dict] = None

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Sales Forecasting Chatbot API",
        "version": "1.0.0"
    }

@app.get("/api/data-summary")
async def get_data_summary():
    """Get overall data summary"""
    try:
        if not forecasting_engine:
            raise HTTPException(status_code=503, detail="Forecasting engine not initialized")

        summary = forecasting_engine.get_data_summary()
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Main chat endpoint - processes natural language queries"""
    try:
        if not all([forecasting_engine, query_processor, viz_generator]):
            raise HTTPException(status_code=503, detail="Services not initialized")

        query = request.message

        # Parse query intent
        intent = query_processor.parse_query(query)
        routing = query_processor.route_query(intent)

        # Execute the appropriate function
        function_name = routing['function']
        parameters = routing['parameters']
        data = None
        visualization = None

        if function_name == 'forecast':
            # Generate forecast
            forecast_df = forecasting_engine.forecast(
                filters=parameters.get('filters'),
                metric=parameters.get('metric', 'revenue'),
                periods=parameters.get('months', 6) * 30
            )

            # Create visualization
            visualization = viz_generator.create_forecast_chart(
                forecast_df,
                f"{parameters.get('metric', 'Revenue').title()} Forecast"
            )

            # Get summary for response
            summary = forecasting_engine.get_forecast_summary(
                filters=parameters.get('filters'),
                metric=parameters.get('metric', 'revenue'),
                months=parameters.get('months', 6)
            )
            data = summary

        elif function_name == 'get_top_performers':
            # Get top performers
            top_performers = forecasting_engine.get_top_performers(
                by=parameters.get('by', 'sales_rep'),
                metric=parameters.get('metric', 'revenue'),
                top_n=parameters.get('top_n', 10)
            )

            # Create visualization
            visualization = viz_generator.create_bar_chart(
                top_performers,
                f"Top {parameters.get('by', 'Sales Reps').title()} by {parameters.get('metric', 'Revenue').title()}",
                parameters.get('by', 'Category'),
                parameters.get('metric', 'Value')
            )

            data = top_performers

        elif function_name == 'get_seasonal_trends':
            # Get seasonal trends
            trends = forecasting_engine.get_seasonal_trends(
                metric=parameters.get('metric', 'revenue'),
                group_by=parameters.get('group_by', 'month')
            )

            # Simplify for visualization
            simplified_trends = {k: v['sum'] for k, v in trends.items()}

            # Create visualization
            visualization = viz_generator.create_line_chart(
                simplified_trends,
                f"Seasonal Trends - {parameters.get('metric', 'Revenue').title()}",
                "Month",
                parameters.get('metric', 'Value')
            )

            data = trends

        elif function_name == 'get_sales_by_dimension':
            # Get sales by dimension
            sales_data = forecasting_engine.get_sales_by_dimension(
                dimension=parameters.get('dimension'),
                metric=parameters.get('metric', 'revenue'),
                top_n=parameters.get('top_n', 10)
            )

            # Create visualization
            viz_type = routing.get('visualization', 'bar')
            if viz_type == 'pie':
                visualization = viz_generator.create_pie_chart(
                    sales_data,
                    f"{parameters.get('metric', 'Revenue').title()} by {parameters.get('dimension', 'Category').title()}"
                )
            else:
                visualization = viz_generator.create_bar_chart(
                    sales_data,
                    f"{parameters.get('metric', 'Revenue').title()} by {parameters.get('dimension', 'Category').title()}",
                    parameters.get('dimension', 'Category'),
                    parameters.get('metric', 'Value')
                )

            data = sales_data

        elif function_name == 'compare_dimensions':
            # Compare dimensions
            comparison = forecasting_engine.compare_dimensions(
                dimension1=parameters.get('dimension1', 'region'),
                dimension2=parameters.get('dimension2', 'product_category'),
                metric=parameters.get('metric', 'revenue')
            )

            # Create visualization
            visualization = viz_generator.create_heatmap(
                comparison,
                f"{parameters.get('metric', 'Revenue').title()} Comparison: {parameters.get('dimension1', 'Region')} vs {parameters.get('dimension2', 'Category')}"
            )

            data = comparison

        elif function_name == 'get_current_year_performance':
            # Get current year performance
            performance = forecasting_engine.get_current_year_performance(
                metric=parameters.get('metric', 'revenue')
            )

            # Create visualization
            visualization = viz_generator.create_line_chart(
                performance['by_month'],
                f"2025 {parameters.get('metric', 'Revenue').title()} by Month",
                "Month",
                parameters.get('metric', 'Value')
            )

            data = performance

        elif function_name == 'get_year_over_year_comparison':
            # Get year-over-year comparison
            yoy = forecasting_engine.get_year_over_year_comparison(
                metric=parameters.get('metric', 'revenue')
            )

            # Create visualization
            visualization = viz_generator.create_bar_chart(
                yoy,
                f"Year-over-Year {parameters.get('metric', 'Revenue').title()} Comparison",
                "Year",
                parameters.get('metric', 'Value')
            )

            data = yoy

        else:  # get_data_summary
            # Get data summary
            summary = forecasting_engine.get_data_summary()

            # Create a simple overview visualization
            revenue_by_region = forecasting_engine.get_sales_by_dimension('region', 'revenue')
            visualization = viz_generator.create_pie_chart(
                revenue_by_region,
                "Revenue Distribution by Region"
            )

            data = summary

        # Generate natural language response
        response_text = query_processor.generate_response_text(query, intent, data)

        return ChatResponse(
            response=response_text,
            visualization=visualization,
            data=data,
            intent=intent.dict()
        )

    except Exception as e:
        print(f"Error processing chat: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/regions")
async def get_regions():
    """Get list of available regions"""
    try:
        if not forecasting_engine:
            raise HTTPException(status_code=503, detail="Forecasting engine not initialized")

        return {"regions": forecasting_engine.df['region'].unique().tolist()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/products")
async def get_products():
    """Get list of available products"""
    try:
        if not forecasting_engine:
            raise HTTPException(status_code=503, detail="Forecasting engine not initialized")

        return {"products": forecasting_engine.df['product'].unique().tolist()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sales-reps")
async def get_sales_reps():
    """Get list of sales representatives"""
    try:
        if not forecasting_engine:
            raise HTTPException(status_code=503, detail="Forecasting engine not initialized")

        return {"sales_reps": forecasting_engine.df['sales_rep'].unique().tolist()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("Starting Sales Forecasting Chatbot API...")
    print("API will be available at: http://localhost:8000")
    print("API docs available at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
