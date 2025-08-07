@echo off
echo ==============================================================================
echo                    DOMAIN AI SYSTEM - WINDOWS SETUP
echo ==============================================================================
echo.

echo Checking prerequisites...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Docker is not installed!
    echo Please install Docker Desktop from: https://www.docker.com/products/docker-desktop/
    echo After installation, restart your computer and run this script again.
    pause
    exit /b 1
)

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Docker is not running!
    echo Please start Docker Desktop and try again.
    pause
    exit /b 1
)

echo Docker is installed and running.

REM Check if docker-compose is available
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Docker Compose is not available!
    echo Please ensure Docker Desktop is properly installed.
    pause
    exit /b 1
)

echo Docker Compose is available.

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env >nul 2>&1
    if %errorlevel% neq 0 (
        echo WARNING: Could not create .env file. Please create it manually.
    ) else (
        echo .env file created successfully.
    )
)

echo.
echo Starting Domain AI System...
echo This may take 5-10 minutes on first run as it downloads all required images.
echo.

REM Build and start services
docker-compose up -d

if %errorlevel% neq 0 (
    echo ERROR: Failed to start services!
    echo Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo ==============================================================================
echo                           SETUP COMPLETED!
echo ==============================================================================
echo.
echo Your Domain AI System is now starting up...
echo.
echo Access URLs:
echo   Frontend: http://localhost:3000
echo   Backend API: http://localhost:8000
echo   AI Services: http://localhost:8001
echo   Grafana: http://localhost:3001
echo   Prometheus: http://localhost:9090
echo.
echo Useful commands:
echo   View logs: docker-compose logs -f
echo   Stop services: docker-compose down
echo   Restart services: docker-compose restart
echo.
echo The system includes voice conversation features:
echo   - Click the microphone button to speak
echo   - AI responses will be spoken automatically
echo   - Use the speaker button to replay AI responses
echo.
pause 