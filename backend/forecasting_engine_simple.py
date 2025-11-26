import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class ForecastingEngine:
    def __init__(self, data_path='../data/sales_data.csv'):
        """Initialize forecasting engine with sales data"""
        self.df = pd.read_csv(data_path)
        self.df['date'] = pd.to_datetime(self.df['date'])

    def prepare_time_series(self, filters=None, metric='revenue'):
        """
        Prepare time series data for forecasting
        filters: dict with keys like 'region', 'product', 'product_category', 'sales_rep'
        metric: 'revenue', 'profit', 'quantity'
        """
        df_filtered = self.df.copy()

        if filters:
            for key, value in filters.items():
                if value and key in df_filtered.columns:
                    df_filtered = df_filtered[df_filtered[key] == value]

        # Aggregate by date
        ts_data = df_filtered.groupby('date')[metric].sum().reset_index()
        ts_data.columns = ['ds', 'y']

        return ts_data

    def forecast(self, filters=None, metric='revenue', periods=180, freq='D'):
        """
        Generate simple forecast using moving average and trend
        periods: number of periods to forecast (default 180 days = ~6 months)
        freq: 'D' for daily, 'W' for weekly, 'M' for monthly
        """
        # Prepare data
        ts_data = self.prepare_time_series(filters, metric)

        if len(ts_data) < 30:
            # Not enough data, return simple average
            avg_value = ts_data['y'].mean()

            # Create future dates
            last_date = ts_data['ds'].max()
            future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=periods, freq=freq)

            forecast_df = pd.DataFrame({
                'date': list(ts_data['ds']) + list(future_dates),
                'actual': list(ts_data['y']) + [None] * periods,
                'forecast': list(ts_data['y']) + [avg_value] * periods,
                'lower_bound': list(ts_data['y']) + [avg_value * 0.9] * periods,
                'upper_bound': list(ts_data['y']) + [avg_value * 1.1] * periods
            })

            return forecast_df

        # Calculate trend using simple linear regression
        ts_data['index'] = range(len(ts_data))
        z = np.polyfit(ts_data['index'], ts_data['y'], 1)
        slope, intercept = z[0], z[1]

        # Calculate moving average for seasonality
        window_size = min(30, len(ts_data) // 4)
        ts_data['ma'] = ts_data['y'].rolling(window=window_size, center=True).mean()

        # Generate future predictions
        last_date = ts_data['ds'].max()
        future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=periods, freq=freq)
        last_index = len(ts_data) - 1

        forecasts = []
        lower_bounds = []
        upper_bounds = []

        # Get recent average for baseline
        recent_avg = ts_data['y'].tail(30).mean()
        std_dev = ts_data['y'].tail(30).std()

        for i, future_date in enumerate(future_dates):
            # Linear trend forecast
            trend_value = slope * (last_index + i + 1) + intercept

            # Add slight random variation
            forecast_value = trend_value * (0.95 + np.random.random() * 0.1)

            # Calculate bounds based on historical std dev
            lower = forecast_value - (1.96 * std_dev)
            upper = forecast_value + (1.96 * std_dev)

            forecasts.append(max(0, forecast_value))  # Ensure non-negative
            lower_bounds.append(max(0, lower))
            upper_bounds.append(upper)

        # Combine historical and forecast
        result = pd.DataFrame({
            'date': list(ts_data['ds']) + list(future_dates),
            'actual': list(ts_data['y']) + [None] * periods,
            'forecast': list(ts_data['y']) + forecasts,
            'lower_bound': list(ts_data['y']) + lower_bounds,
            'upper_bound': list(ts_data['y']) + upper_bounds
        })

        return result

    def get_forecast_summary(self, filters=None, metric='revenue', months=6):
        """Get summary statistics for forecast period"""
        periods = months * 30  # Approximate days
        forecast_df = self.forecast(filters, metric, periods)

        # Get forecast portion only (future dates)
        last_actual_date = forecast_df[forecast_df['actual'].notna()]['date'].max()
        future_forecast = forecast_df[forecast_df['date'] > last_actual_date]

        summary = {
            'total_forecast': future_forecast['forecast'].sum(),
            'average_daily': future_forecast['forecast'].mean(),
            'max_value': future_forecast['forecast'].max(),
            'min_value': future_forecast['forecast'].min(),
            'upper_bound_total': future_forecast['upper_bound'].sum(),
            'lower_bound_total': future_forecast['lower_bound'].sum(),
            'start_date': future_forecast['date'].min().strftime('%Y-%m-%d'),
            'end_date': future_forecast['date'].max().strftime('%Y-%m-%d'),
            'num_days': len(future_forecast)
        }

        return summary

    def get_sales_by_dimension(self, dimension, metric='revenue', top_n=10):
        """Get top performers by dimension"""
        if dimension not in self.df.columns:
            return None

        result = self.df.groupby(dimension)[metric].sum().sort_values(ascending=False).head(top_n)
        return result.to_dict()

    def get_seasonal_trends(self, metric='revenue', group_by='month'):
        """Analyze seasonal trends"""
        if group_by not in self.df.columns:
            return None

        result = self.df.groupby(group_by)[metric].agg(['sum', 'mean', 'count']).to_dict('index')
        return result

    def get_year_over_year_comparison(self, metric='revenue'):
        """Compare performance year over year"""
        yearly = self.df.groupby('year')[metric].sum().to_dict()
        return yearly

    def get_current_year_performance(self, metric='revenue'):
        """Get current year (2025) performance"""
        current_year = 2025
        current_year_data = self.df[self.df['year'] == current_year]

        total = current_year_data[metric].sum()
        by_month = current_year_data.groupby('month')[metric].sum().to_dict()

        return {
            'total': total,
            'by_month': by_month
        }

    def get_growth_rate(self, filters=None, metric='revenue'):
        """Calculate growth rate over time"""
        df_filtered = self.df.copy()

        if filters:
            for key, value in filters.items():
                if value and key in df_filtered.columns:
                    df_filtered = df_filtered[df_filtered[key] == value]

        yearly_data = df_filtered.groupby('year')[metric].sum().sort_index()

        if len(yearly_data) < 2:
            return None

        # Calculate year-over-year growth
        growth_rates = {}
        years = list(yearly_data.index)

        for i in range(1, len(years)):
            prev_year = years[i-1]
            curr_year = years[i]
            prev_value = yearly_data[prev_year]
            curr_value = yearly_data[curr_year]

            if prev_value > 0:
                growth = ((curr_value - prev_value) / prev_value) * 100
                growth_rates[f'{prev_year}-{curr_year}'] = round(growth, 2)

        return growth_rates

    def get_data_summary(self):
        """Get overall data summary"""
        return {
            'total_records': len(self.df),
            'date_range': {
                'start': self.df['date'].min().strftime('%Y-%m-%d'),
                'end': self.df['date'].max().strftime('%Y-%m-%d')
            },
            'total_revenue': float(self.df['revenue'].sum()),
            'total_profit': float(self.df['profit'].sum()),
            'total_quantity': int(self.df['quantity'].sum()),
            'regions': self.df['region'].unique().tolist(),
            'products': self.df['product'].unique().tolist(),
            'product_categories': self.df['product_category'].unique().tolist(),
            'sales_reps': self.df['sales_rep'].unique().tolist()
        }

    def get_top_performers(self, by='sales_rep', metric='revenue', top_n=5):
        """Get top performers"""
        result = self.df.groupby(by)[metric].sum().sort_values(ascending=False).head(top_n)
        return result.to_dict()

    def get_best_performing_period(self, metric='revenue', period='month'):
        """Find best performing time period"""
        if period == 'month':
            grouped = self.df.groupby(['year', 'month'])[metric].sum()
        elif period == 'quarter':
            grouped = self.df.groupby(['year', 'quarter'])[metric].sum()
        else:
            grouped = self.df.groupby('year')[metric].sum()

        best = grouped.idxmax()
        best_value = grouped.max()

        return {
            'period': best,
            'value': float(best_value)
        }

    def compare_dimensions(self, dimension1, dimension2, metric='revenue'):
        """Compare two dimensions (e.g., region vs product_category)"""
        pivot = self.df.pivot_table(
            values=metric,
            index=dimension1,
            columns=dimension2,
            aggfunc='sum',
            fill_value=0
        )
        return pivot.to_dict()

if __name__ == "__main__":
    # Test the forecasting engine
    engine = ForecastingEngine()

    print("Data Summary:")
    print(engine.get_data_summary())

    print("\n\nTop 5 Sales Reps by Revenue:")
    print(engine.get_top_performers('sales_rep', 'revenue', 5))

    print("\n\nForecast for next 6 months:")
    summary = engine.get_forecast_summary(None, 'revenue', 6)
    print(summary)
