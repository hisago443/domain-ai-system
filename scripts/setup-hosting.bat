@echo off
setlocal enabledelayedexpansion

REM Domain AI System - Hosting Setup Script for Windows
REM This script sets up the complete RAG application for hosting

echo ==========================================
echo Domain AI System - Hosting Setup
echo ==========================================
echo.

REM Check if we're in the right directory
if not exist "docker-compose.yml" (
    echo [ERROR] Please run this script from the domain-ai-system directory
    exit /b 1
)

REM Check if Docker is installed
echo [INFO] Checking Docker installation...
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

echo [SUCCESS] Docker and Docker Compose are installed

REM Create environment file
echo [INFO] Setting up environment configuration...
if not exist ".env" (
    (
        echo # Domain AI System - Environment Configuration
        echo.
        echo # =============================================================================
        echo # DATABASE CONFIGURATION
        echo # =============================================================================
        echo DATABASE_URL=postgresql://postgres:password@postgres:5432/domain_ai
        echo POSTGRES_DB=domain_ai
        echo POSTGRES_USER=postgres
        echo POSTGRES_PASSWORD=password
        echo.
        echo # =============================================================================
        echo # REDIS CONFIGURATION
        echo # =============================================================================
        echo REDIS_URL=redis://redis:6379
        echo REDIS_PASSWORD=your_redis_password_here
        echo.
        echo # =============================================================================
        echo # AI SERVICES CONFIGURATION
        echo # =============================================================================
        echo OLLAMA_BASE_URL=http://ai-services:11434
        echo QDRANT_URL=http://qdrant:6333
        echo DEFAULT_MODEL=llama3.2
        echo EMBEDDING_MODEL=all-MiniLM-L6-v2
        echo.
        echo # =============================================================================
        echo # SECURITY CONFIGURATION
        echo # =============================================================================
        echo SECRET_KEY=your-super-secret-key-change-this-in-production
        echo JWT_SECRET_KEY=your-jwt-secret-key-change-this-in-production
        echo JWT_ALGORITHM=HS256
        echo ACCESS_TOKEN_EXPIRE_MINUTES=30
        echo.
        echo # =============================================================================
        echo # FRONTEND CONFIGURATION
        echo # =============================================================================
        echo NEXT_PUBLIC_API_URL=http://localhost:8000
        echo NEXT_PUBLIC_AI_SERVICES_URL=http://localhost:8001
        echo NEXT_PUBLIC_APP_NAME=Domain AI System
        echo.
        echo # =============================================================================
        echo # MONITORING CONFIGURATION
        echo # =============================================================================
        echo PROMETHEUS_ENABLED=true
        echo GRAFANA_ENABLED=true
        echo GRAFANA_PASSWORD=admin
        echo.
        echo # =============================================================================
        echo # FILE UPLOAD CONFIGURATION
        echo # =============================================================================
        echo MAX_FILE_SIZE=10485760
        echo ALLOWED_FILE_TYPES=pdf,docx,xlsx,txt
        echo UPLOAD_DIR=/app/uploads
        echo.
        echo # =============================================================================
        echo # PRODUCTION SETTINGS
        echo # =============================================================================
        echo ENVIRONMENT=development
        echo DEBUG=true
        echo LOG_LEVEL=INFO
        echo.
        echo # =============================================================================
        echo # CORS SETTINGS
        echo # =============================================================================
        echo CORS_ORIGINS=http://localhost:3000,http://localhost:8000
        echo ALLOWED_HOSTS=localhost,127.0.0.1
        echo.
        echo # =============================================================================
        echo # AI MODEL SETTINGS
        echo # =============================================================================
        echo MODEL_TEMPERATURE=0.7
        echo MODEL_MAX_TOKENS=4096
        echo MODEL_TOP_P=0.9
        echo MODEL_FREQUENCY_PENALTY=0.0
        echo MODEL_PRESENCE_PENALTY=0.0
        echo.
        echo # =============================================================================
        echo # VECTOR DATABASE SETTINGS
        echo # =============================================================================
        echo VECTOR_DIMENSION=384
        echo SIMILARITY_THRESHOLD=0.7
        echo MAX_RESULTS=10
        echo.
        echo # =============================================================================
        echo # VOICE CONVERSATION SETTINGS
        echo # =============================================================================
        echo ENABLE_VOICE=true
        echo SPEECH_RECOGNITION_LANGUAGE=en-US
        echo TEXT_TO_SPEECH_VOICE=en-US-Neural2-F
        echo.
        echo # =============================================================================
        echo # BACKUP SETTINGS
        echo # =============================================================================
        echo BACKUP_ENABLED=true
        echo BACKUP_RETENTION_DAYS=30
        echo BACKUP_SCHEDULE=0 2 * * *
    ) > .env
    echo [SUCCESS] Created .env file
) else (
    echo [WARNING] .env file already exists
)

REM Check if production flag is provided
if "%1"=="--production" (
    echo [INFO] Setting up production deployment...
    if not exist ".env.prod" (
        copy .env .env.prod >nul
        echo [WARNING] Please edit .env.prod with production values
    )
    echo [INFO] Starting production services...
    docker-compose -f docker-compose.prod.yml --env-file .env.prod up -d
    echo [SUCCESS] Production deployment started
    goto :end
)

REM Development setup
echo [INFO] Building and starting services...

REM Build all services
echo [INFO] Building Docker images...
docker-compose build

REM Start services
echo [INFO] Starting services...
docker-compose up -d

REM Wait for services to be ready
echo [INFO] Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Initialize database
echo [INFO] Initializing database...
docker-compose exec backend python init_db.py

REM Download AI models
echo [INFO] Downloading AI models...
docker-compose exec ai-services ollama pull llama3.2

REM Show status
echo [INFO] Checking service status...
docker-compose ps

echo.
echo [SUCCESS] 🎉 Domain AI System is now running!
echo.
echo 📱 Access your RAG application:
echo    Frontend:     http://localhost:3000
echo    Backend API:  http://localhost:8000
echo    AI Services:  http://localhost:8001
echo    Grafana:      http://localhost:3001 ^(admin/admin^)
echo    Prometheus:   http://localhost:9090
echo.
echo 📊 Health Check URLs:
echo    Frontend:     http://localhost:3000/api/health
echo    Backend:      http://localhost:8000/health
echo    AI Services:  http://localhost:8001/health
echo.
echo 🔧 Useful commands:
echo    View logs:    docker-compose logs -f
echo    Stop:         docker-compose down
echo    Restart:      docker-compose restart
echo    Update:       docker-compose pull ^&^& docker-compose up -d
echo.

:end
pause 