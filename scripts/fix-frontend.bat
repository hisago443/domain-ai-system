@echo off
setlocal enabledelayedexpansion

REM Domain AI System - Frontend Fix Script for Windows
REM This script fixes common frontend compilation issues

echo ==========================================
echo Frontend Fix Script
echo ==========================================
echo.

REM Check if we're in the right directory
if not exist "docker-compose.yml" (
    echo [ERROR] Please run this script from the domain-ai-system directory
    exit /b 1
)

echo [INFO] Fixing frontend compilation issues...

REM Install missing dependencies
echo [INFO] Installing missing dependencies...
cd frontend

REM Install dependencies
call npm install

REM Install specific missing packages
call npm install @tanstack/react-query@^5.0.0 next-themes@^0.2.0

echo [SUCCESS] Dependencies installed
cd ..

REM Clear Next.js cache
echo [INFO] Clearing Next.js cache...
cd frontend

REM Remove .next directory
if exist ".next" rmdir /s /q .next

REM Clear node_modules and reinstall if needed
if "%1"=="--clean" (
    echo [INFO] Performing clean install...
    if exist "node_modules" rmdir /s /q node_modules
    if exist "package-lock.json" del package-lock.json
    call npm install
)

cd ..

echo [SUCCESS] Cache cleared

REM Rebuild frontend container
echo [INFO] Rebuilding frontend container...

REM Stop frontend container
docker-compose stop frontend

REM Remove frontend container
docker-compose rm -f frontend

REM Rebuild frontend
docker-compose build frontend

REM Start frontend
docker-compose up -d frontend

echo [SUCCESS] Frontend container rebuilt

REM Check frontend health
echo [INFO] Checking frontend health...

REM Wait for frontend to start
timeout /t 10 /nobreak >nul

REM Check if frontend is responding
curl -s http://localhost:3000 >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Frontend may still be starting up...
    echo [INFO] Check logs with: docker-compose logs frontend
) else (
    echo [SUCCESS] Frontend is running at http://localhost:3000
)

echo.
echo [SUCCESS] 🎉 Frontend fix complete!
echo.
echo 📱 Access your application:
echo    Frontend: http://localhost:3000
echo    Backend:  http://localhost:8000
echo    AI Services: http://localhost:8001
echo.
echo 🔧 If issues persist:
echo    - Check logs: docker-compose logs frontend
echo    - Restart all: docker-compose restart
echo    - Clean install: scripts\fix-frontend.bat --clean
echo.

pause 