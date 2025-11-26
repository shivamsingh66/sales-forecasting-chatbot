import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Dict, Any
import json

class VisualizationGenerator:
    def __init__(self):
        """Initialize visualization generator"""
        self.color_scheme = {
            'primary': '#3b82f6',
            'secondary': '#8b5cf6',
            'success': '#10b981',
            'warning': '#f59e0b',
            'danger': '#ef4444'
        }

    def create_forecast_chart(self, forecast_data: pd.DataFrame, title: str = "Sales Forecast") -> Dict:
        """Create forecast visualization with historical and predicted values"""
        fig = go.Figure()

        # Historical data
        historical = forecast_data[forecast_data['actual'].notna()]
        fig.add_trace(go.Scatter(
            x=historical['date'],
            y=historical['actual'],
            mode='lines',
            name='Historical',
            line=dict(color=self.color_scheme['primary'], width=2)
        ))

        # Forecast data
        future = forecast_data[forecast_data['actual'].isna()]
        fig.add_trace(go.Scatter(
            x=future['date'],
            y=future['forecast'],
            mode='lines',
            name='Forecast',
            line=dict(color=self.color_scheme['success'], width=2, dash='dash')
        ))

        # Confidence interval
        fig.add_trace(go.Scatter(
            x=future['date'],
            y=future['upper_bound'],
            mode='lines',
            name='Upper Bound',
            line=dict(width=0),
            showlegend=False
        ))

        fig.add_trace(go.Scatter(
            x=future['date'],
            y=future['lower_bound'],
            mode='lines',
            name='Lower Bound',
            line=dict(width=0),
            fillcolor='rgba(16, 185, 129, 0.2)',
            fill='tonexty',
            showlegend=True
        ))

        fig.update_layout(
            title=title,
            xaxis_title="Date",
            yaxis_title="Value",
            hovermode='x unified',
            template='plotly_white',
            height=500
        )

        return json.loads(fig.to_json())

    def create_bar_chart(self, data: Dict, title: str = "Comparison", x_label: str = "", y_label: str = "Value") -> Dict:
        """Create bar chart for comparisons"""
        if isinstance(data, dict):
            x = list(data.keys())
            y = list(data.values())
        else:
            return {}

        fig = go.Figure(data=[
            go.Bar(
                x=x,
                y=y,
                marker_color=self.color_scheme['primary'],
                text=y,
                texttemplate='%{text:,.0f}',
                textposition='outside'
            )
        ])

        fig.update_layout(
            title=title,
            xaxis_title=x_label,
            yaxis_title=y_label,
            template='plotly_white',
            height=500,
            showlegend=False
        )

        return json.loads(fig.to_json())

    def create_pie_chart(self, data: Dict, title: str = "Distribution") -> Dict:
        """Create pie chart for distributions"""
        if isinstance(data, dict):
            labels = list(data.keys())
            values = list(data.values())
        else:
            return {}

        fig = go.Figure(data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.3,
                textinfo='label+percent',
                textposition='outside'
            )
        ])

        fig.update_layout(
            title=title,
            template='plotly_white',
            height=500
        )

        return json.loads(fig.to_json())

    def create_line_chart(self, data: Dict, title: str = "Trend", x_label: str = "Period", y_label: str = "Value") -> Dict:
        """Create line chart for trends"""
        if isinstance(data, dict):
            # Handle nested dict (e.g., seasonal trends)
            if isinstance(list(data.values())[0], dict):
                # Extract 'sum' or first key
                y_data = [v.get('sum', v.get('mean', 0)) for v in data.values()]
                x_data = list(data.keys())
            else:
                x_data = list(data.keys())
                y_data = list(data.values())
        else:
            return {}

        fig = go.Figure(data=[
            go.Scatter(
                x=x_data,
                y=y_data,
                mode='lines+markers',
                line=dict(color=self.color_scheme['primary'], width=3),
                marker=dict(size=8)
            )
        ])

        fig.update_layout(
            title=title,
            xaxis_title=x_label,
            yaxis_title=y_label,
            template='plotly_white',
            height=500,
            showlegend=False
        )

        return json.loads(fig.to_json())

    def create_heatmap(self, data: Dict, title: str = "Comparison Heatmap") -> Dict:
        """Create heatmap for multi-dimensional comparisons"""
        if isinstance(data, dict) and len(data) > 0:
            # Convert to DataFrame for easier handling
            df = pd.DataFrame(data)

            fig = go.Figure(data=go.Heatmap(
                z=df.values,
                x=df.columns.tolist(),
                y=df.index.tolist(),
                colorscale='Blues',
                text=df.values,
                texttemplate='%{text:,.0f}',
                textfont={"size": 10}
            ))

            fig.update_layout(
                title=title,
                template='plotly_white',
                height=500
            )

            return json.loads(fig.to_json())
        return {}

    def create_multi_bar_chart(self, data: Dict, title: str = "Multi-Dimensional Comparison") -> Dict:
        """Create grouped bar chart"""
        df = pd.DataFrame(data)

        fig = go.Figure()

        for column in df.columns:
            fig.add_trace(go.Bar(
                x=df.index.tolist(),
                y=df[column].tolist(),
                name=str(column)
            ))

        fig.update_layout(
            title=title,
            barmode='group',
            template='plotly_white',
            height=500,
            xaxis_title="Category",
            yaxis_title="Value"
        )

        return json.loads(fig.to_json())

    def create_table(self, data: Any, title: str = "Data Table") -> Dict:
        """Create table visualization"""
        if isinstance(data, dict):
            # Convert dict to DataFrame
            if isinstance(list(data.values())[0], dict):
                df = pd.DataFrame(data).T
            else:
                df = pd.DataFrame(list(data.items()), columns=['Key', 'Value'])
        elif isinstance(data, pd.DataFrame):
            df = data
        else:
            return {}

        # Format numbers
        for col in df.columns:
            if df[col].dtype in ['float64', 'int64']:
                df[col] = df[col].apply(lambda x: f"{x:,.2f}" if isinstance(x, float) else f"{x:,}")

        fig = go.Figure(data=[go.Table(
            header=dict(
                values=list(df.columns),
                fill_color=self.color_scheme['primary'],
                font=dict(color='white', size=12),
                align='left'
            ),
            cells=dict(
                values=[df[col].tolist() for col in df.columns],
                fill_color='white',
                align='left',
                font=dict(size=11)
            )
        )])

        fig.update_layout(
            title=title,
            height=min(500, len(df) * 30 + 100)
        )

        return json.loads(fig.to_json())

    def generate_visualization(self, data: Any, viz_type: str, title: str = "Visualization", **kwargs) -> Dict:
        """Generate visualization based on type"""
        if viz_type == 'line':
            return self.create_line_chart(data, title, kwargs.get('x_label', 'X'), kwargs.get('y_label', 'Y'))
        elif viz_type == 'bar':
            return self.create_bar_chart(data, title, kwargs.get('x_label', ''), kwargs.get('y_label', 'Value'))
        elif viz_type == 'pie':
            return self.create_pie_chart(data, title)
        elif viz_type == 'heatmap':
            return self.create_heatmap(data, title)
        elif viz_type == 'table':
            return self.create_table(data, title)
        elif viz_type == 'forecast':
            return self.create_forecast_chart(data, title)
        else:
            # Default to bar chart
            return self.create_bar_chart(data, title)

if __name__ == "__main__":
    # Test visualization generator
    generator = VisualizationGenerator()

    # Test bar chart
    test_data = {
        'John Smith': 150000,
        'Sarah Johnson': 145000,
        'Michael Chen': 140000,
        'Emily Davis': 135000
    }

    chart = generator.create_bar_chart(test_data, "Top Sales Reps", "Sales Rep", "Revenue ($)")
    print("Bar chart created successfully")
