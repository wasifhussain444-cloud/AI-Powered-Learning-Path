@echo off
echo ================================================
echo AI-Powered Personalized Learning Path Generator
echo Author: Ahmed Ziauddin
echo Powered by: EnochTech
echo ================================================
echo.

echo Checking Docker installation...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Docker is not installed or not running!
    echo Please install Docker Desktop and ensure it is running.
    pause
    exit /b 1
)

echo Docker found! Starting application...
echo.

echo Stopping any existing containers...
docker-compose down

echo.
echo Building and starting containers...
docker-compose up --build -d

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Failed to start containers!
    echo Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo ================================================
echo Application started successfully!
echo ================================================
echo.
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo Waiting for services to be ready...
timeout /t 10 /nobreak >nul

echo.
echo Checking container status...
docker-compose ps

echo.
echo ================================================
echo Opening application in browser...
echo ================================================
start http://localhost:3000

echo.
echo Application is running!
echo Press Ctrl+C to view logs or close this window.
echo To stop the application, run: docker-compose down
echo.

docker-compose logs -f
