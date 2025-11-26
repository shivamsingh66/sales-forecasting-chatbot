@echo off
echo ================================
echo Starting Sales Forecasting Chatbot
echo ================================
echo.

echo Starting Backend Server...
start cmd /k "cd backend && venv\Scripts\activate && python main.py"

timeout /t 5

echo Starting Frontend...
start cmd /k "cd frontend && npm start"

echo.
echo ================================
echo Application is starting...
echo ================================
echo.
echo Backend will be available at: http://localhost:8000
echo Frontend will be available at: http://localhost:3000
echo.
echo Press any key to close this window...
pause > nul
