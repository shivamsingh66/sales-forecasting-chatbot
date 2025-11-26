#!/bin/bash

echo "================================"
echo "Sales Forecasting Chatbot Setup"
echo "================================"
echo ""

echo "Step 1: Setting up Backend..."
cd backend

echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "Step 2: Generating sample data..."
python data_generator.py

cd ..

echo ""
echo "Step 3: Setting up Frontend..."
cd frontend

echo "Installing Node.js dependencies..."
npm install

cd ..

echo ""
echo "================================"
echo "Setup Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Copy backend/.env.example to backend/.env"
echo "2. Add your OpenAI API key to backend/.env"
echo "3. Run './start.sh' to start the application"
echo ""
