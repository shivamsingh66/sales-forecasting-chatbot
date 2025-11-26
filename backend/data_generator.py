import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class SalesDataGenerator:
    def __init__(self, start_date='2021-01-01', end_date='2025-11-21'):
        self.start_date = pd.to_datetime(start_date)
        self.end_date = pd.to_datetime(end_date)

        # Define dimensions
        self.regions = ['Asia', 'Europe', 'America', 'Australia']
        self.products = [
            'Laptop', 'Desktop', 'Tablet', 'Smartphone',
            'Monitor', 'Keyboard', 'Mouse', 'Headphones',
            'Webcam', 'Printer', 'Scanner', 'Router'
        ]
        self.product_categories = {
            'Laptop': 'Computers', 'Desktop': 'Computers',
            'Tablet': 'Mobile Devices', 'Smartphone': 'Mobile Devices',
            'Monitor': 'Accessories', 'Keyboard': 'Accessories',
            'Mouse': 'Accessories', 'Headphones': 'Accessories',
            'Webcam': 'Peripherals', 'Printer': 'Peripherals',
            'Scanner': 'Peripherals', 'Router': 'Networking'
        }

        self.sales_reps = [
            'John Smith', 'Sarah Johnson', 'Michael Chen', 'Emily Davis',
            'David Rodriguez', 'Lisa Anderson', 'James Wilson', 'Maria Garcia',
            'Robert Taylor', 'Jennifer Martinez', 'William Brown', 'Jessica Lee'
        ]

        # Region-rep mapping (some reps work in specific regions)
        self.region_reps = {
            'Asia': ['Michael Chen', 'Sarah Johnson', 'Jessica Lee'],
            'Europe': ['Emily Davis', 'James Wilson', 'Lisa Anderson'],
            'America': ['John Smith', 'David Rodriguez', 'Robert Taylor'],
            'Australia': ['Maria Garcia', 'Jennifer Martinez', 'William Brown']
        }

        # Base prices for products
        self.base_prices = {
            'Laptop': 1200, 'Desktop': 900, 'Tablet': 500, 'Smartphone': 700,
            'Monitor': 300, 'Keyboard': 80, 'Mouse': 40, 'Headphones': 150,
            'Webcam': 120, 'Printer': 250, 'Scanner': 180, 'Router': 90
        }

        # Regional multipliers (cost of doing business)
        self.region_multipliers = {
            'Asia': 0.85,
            'Europe': 1.15,
            'America': 1.0,
            'Australia': 1.1
        }

        # Seasonal factors (monthly)
        self.seasonal_factors = {
            1: 0.85, 2: 0.80, 3: 0.90, 4: 0.95,  # Q1 - slower
            5: 1.0, 6: 1.05, 7: 1.10, 8: 1.05,   # Q2-Q3 - picking up
            9: 1.15, 10: 1.20, 11: 1.30, 12: 1.40 # Q4 - holiday season
        }

    def generate_sales_data(self):
        """Generate comprehensive sales data"""
        sales_records = []

        # Generate daily data
        date_range = pd.date_range(self.start_date, self.end_date, freq='D')

        for date in date_range:
            # Number of transactions per day (3-15)
            num_transactions = random.randint(3, 15)

            for _ in range(num_transactions):
                region = random.choice(self.regions)
                product = random.choice(self.products)
                sales_rep = random.choice(self.region_reps[region])

                # Calculate quantity (1-50 units)
                quantity = random.randint(1, 50)

                # Calculate price with variations
                base_price = self.base_prices[product]
                region_mult = self.region_multipliers[region]
                seasonal_mult = self.seasonal_factors[date.month]

                # Add some randomness (-10% to +15%)
                random_mult = random.uniform(0.90, 1.15)

                unit_price = base_price * region_mult * random_mult
                revenue = unit_price * quantity

                # Add yearly growth trend (5% per year)
                years_from_start = (date - self.start_date).days / 365
                growth_mult = (1.05 ** years_from_start)
                revenue *= growth_mult * seasonal_mult

                # Calculate cost (60-75% of revenue)
                cost = revenue * random.uniform(0.60, 0.75)
                profit = revenue - cost

                sales_records.append({
                    'date': date,
                    'region': region,
                    'product': product,
                    'product_category': self.product_categories[product],
                    'sales_rep': sales_rep,
                    'quantity': quantity,
                    'unit_price': round(unit_price, 2),
                    'revenue': round(revenue, 2),
                    'cost': round(cost, 2),
                    'profit': round(profit, 2)
                })

        df = pd.DataFrame(sales_records)

        # Add additional time-based columns
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['quarter'] = df['date'].dt.quarter
        df['day_of_week'] = df['date'].dt.day_name()
        df['week'] = df['date'].dt.isocalendar().week

        return df

    def save_data(self, df, filename='sales_data.csv'):
        """Save generated data to CSV"""
        df.to_csv(filename, index=False)
        print(f"Data saved to {filename}")
        print(f"Total records: {len(df)}")
        print(f"Date range: {df['date'].min()} to {df['date'].max()}")
        print(f"\nData summary:")
        print(f"Total Revenue: ${df['revenue'].sum():,.2f}")
        print(f"Total Profit: ${df['profit'].sum():,.2f}")
        print(f"\nRecords by Region:")
        print(df['region'].value_counts())
        print(f"\nRecords by Product Category:")
        print(df['product_category'].value_counts())

if __name__ == "__main__":
    generator = SalesDataGenerator()
    df = generator.generate_sales_data()
    generator.save_data(df, '../data/sales_data.csv')
