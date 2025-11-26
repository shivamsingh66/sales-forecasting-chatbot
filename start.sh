#!/bin/bash

echo "================================"
echo "Starting Sales Forecasting Chatbot"
echo "================================"
echo ""

echo "Starting Backend Server..."
cd backend
source venv/bin/activate
python main.py &
BACKEND_PID=$!

cd ..

echo "Starting Frontend..."
cd frontend
npm start &
FRONTEND_PID=$!

echo ""
echo "================================"
echo "Application is running!"
echo "================================"
echo ""
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
