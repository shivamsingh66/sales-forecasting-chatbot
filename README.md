# Sales Forecasting Chatbot 📊

> An AI-powered ChatGPT-like interface for sales forecasting and analytics with natural language querying capabilities.

![Status](https://img.shields.io/badge/status-active-success.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![React](https://img.shields.io/badge/react-18.2+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🚀 Quick Start

**Get up and running in 10 minutes!**

```bash
# Windows
setup.bat
# Edit backend\.env and add your OpenAI API key
start.bat

# Mac/Linux
chmod +x setup.sh start.sh
./setup.sh
# Edit backend/.env and add your OpenAI API key
./start.sh
```

📖 **New to the project?** See [QUICKSTART.md](QUICKSTART.md) for detailed instructions.

## ✨ Key Features

### 🤖 Natural Language Interface
Ask questions in plain English:
- "What are the total sales this year?"
- "Show me forecast for next 6 months"
- "Who is the top performing sales rep?"
- "Which region has the highest revenue?"

### 📈 Advanced Forecasting
- **Time Horizons**: 6 months, 1 year, 2 years
- **Prophet-based**: Industry-leading time series forecasting
- **Confidence Intervals**: Upper and lower bounds
- **Seasonal Detection**: Automatic pattern recognition

### 📊 Multi-Dimensional Analysis
- **Regions**: Asia, Europe, America, Australia
- **Products**: 12 products across 5 categories
- **Sales Reps**: Individual performance tracking
- **Time-based**: Daily, monthly, quarterly, yearly

### 🎨 Interactive Visualizations
- Line charts for trends and forecasts
- Bar charts for comparisons
- Pie charts for distributions
- Heatmaps for multi-dimensional analysis
- Responsive and downloadable

### 🧠 Intelligent Query Processing
- LLM-powered intent recognition
- Automatic query routing
- Context-aware responses
- Natural language generation

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **Prophet** - Time series forecasting by Meta
- **LangChain + OpenAI** - Natural language processing
- **Pandas & NumPy** - Data manipulation
- **Plotly** - Interactive visualizations
- **Python 3.10+**

### Frontend
- **React 18.2** - UI framework
- **Plotly.js** - Chart rendering
- **Axios** - HTTP client
- **Modern CSS** - Responsive design

## 📂 Project Structure

```
sales-forecasting-chatbot/
├── backend/
│   ├── main.py                  # FastAPI application
│   ├── data_generator.py        # Synthetic data generation
│   ├── forecasting_engine.py    # Prophet forecasting
│   ├── query_processor.py       # LLM query parsing
│   ├── visualization_generator.py # Chart generation
│   ├── requirements.txt         # Python dependencies
│   └── .env.example            # Environment template
├── frontend/
│   ├── src/
│   │   ├── App.js              # Main React component
│   │   ├── App.css             # Styling
│   │   └── index.js            # Entry point
│   ├── public/
│   └── package.json            # Node dependencies
├── data/
│   └── sales_data.csv          # Generated sales data
├── README.md                   # This file
├── QUICKSTART.md              # Quick start guide
├── SETUP_GUIDE.md             # Detailed setup
├── FEATURES.md                # Feature documentation
├── ARCHITECTURE.md            # Technical architecture
├── setup.bat / setup.sh       # Setup scripts
└── start.bat / start.sh       # Start scripts
```

## 📖 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 10 minutes
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Comprehensive setup guide
- **[FEATURES.md](FEATURES.md)** - Full feature list and examples
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Technical architecture and design

## 💡 Sample Queries

### Forecasting
```
"Forecast revenue for next 6 months"
"What will be the sales in Q1 2026?"
"Predict profit for next year in Asia"
```

### Analysis
```
"What are total sales this year?"
"Show me year-over-year comparison"
"How much profit in 2024?"
```

### Performance
```
"Who is the top performing sales rep?"
"Which region has highest revenue?"
"Show me top 5 products by profit"
```

### Trends
```
"Show me seasonal trends"
"What are the monthly patterns?"
"When do we have peak sales?"
```

## 🔧 Configuration

### API Keys

Create `backend/.env`:
```env
OPENAI_API_KEY=sk-your-key-here
```

### Alternative LLM Providers

The system supports multiple LLM providers. Edit `backend/query_processor.py`:

```python
# OpenAI (default)
from langchain_openai import ChatOpenAI
self.llm = ChatOpenAI(model="gpt-4o-mini")

# Anthropic Claude
from langchain_anthropic import ChatAnthropic
self.llm = ChatAnthropic(model="claude-3-sonnet-20240229")

# Local LLM (Ollama)
from langchain_community.llms import Ollama
self.llm = Ollama(model="llama2")
```

## 🎯 Use Cases

- **Sales Planning** - Forecast future revenue for budgeting
- **Performance Management** - Track and compare sales reps
- **Strategic Decisions** - Identify trends and opportunities
- **Executive Reporting** - Generate instant insights
- **Trend Analysis** - Understand seasonal patterns

## 🏗️ Architecture

```
User Query → LLM Parser → Query Router → Forecasting Engine
                                      ↓
                               Data Analysis
                                      ↓
                          Visualization Generator
                                      ↓
                            Natural Language Response
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed technical architecture.

## 🚦 System Requirements

- Python 3.8+ (3.10 recommended)
- Node.js 16+
- 2GB free disk space
- OpenAI API key (or alternative LLM provider)

## 📊 Data

### Generated Data
- **Date Range**: 2021-01-01 to 2025-11-21
- **Records**: ~60,000+ transactions
- **Dimensions**: Region, Product, Sales Rep, Time
- **Metrics**: Revenue, Profit, Quantity

### Custom Data
Replace `data/sales_data.csv` with your data. Required columns:
```
date, region, product, product_category, sales_rep,
quantity, revenue, profit
```

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional forecasting models
- More visualization types
- Real-time data integration
- Multi-language support
- Mobile app

## 📝 License

MIT License - feel free to use for commercial and personal projects.

## 🙏 Acknowledgments

- **Facebook Prophet** - Time series forecasting
- **OpenAI** - Natural language processing
- **FastAPI** - Web framework
- **Plotly** - Visualizations
- **React** - Frontend framework

## 📞 Support

- 📖 Check the documentation
- 🐛 For bugs, check console logs
- 💡 See [FEATURES.md](FEATURES.md) for capabilities
- 🏗️ See [ARCHITECTURE.md](ARCHITECTURE.md) for technical details

## 🎉 What's Next?

1. ✅ Complete setup (see [QUICKSTART.md](QUICKSTART.md))
2. 🧪 Try sample queries
3. 📊 Customize for your data
4. 🚀 Deploy to production
5. 📈 Monitor and optimize

---

**Ready to start?** Run `setup.bat` (Windows) or `./setup.sh` (Mac/Linux) and follow the prompts!
