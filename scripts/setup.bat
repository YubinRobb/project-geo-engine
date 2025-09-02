@echo off
REM =============================================================================
REM GEO-Engine Development Environment Setup Script (Windows)
REM =============================================================================

echo 🚀 Setting up GEO-Engine development environment...

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js is not installed. Please install Node.js 18+ and try again.
    pause
    exit /b 1
)

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.11+ and try again.
    pause
    exit /b 1
)

echo ✅ Prerequisites check passed

REM Setup environment file
if not exist .env (
    if exist .env.example (
        copy .env.example .env
        echo ✅ Created .env file from .env.example
        echo ⚠️  Please edit .env file with your actual configuration values
    ) else (
        echo ❌ .env.example file not found
        pause
        exit /b 1
    )
) else (
    echo ⚠️  .env file already exists, skipping creation
)

REM Install root dependencies
echo 📦 Installing root dependencies...
npm install
if %errorlevel% neq 0 (
    echo ❌ Failed to install root dependencies
    pause
    exit /b 1
)
echo ✅ Root dependencies installed

REM Setup frontend
echo 🌐 Setting up frontend (Next.js)...
cd frontend
npm install
if %errorlevel% neq 0 (
    echo ❌ Failed to install frontend dependencies
    pause
    exit /b 1
)
cd ..
echo ✅ Frontend dependencies installed

REM Setup backend
echo 🔧 Setting up backend (FastAPI)...
cd backend
if not exist venv (
    python -m venv venv
    echo ✅ Created Python virtual environment
) else (
    echo ⚠️  Virtual environment already exists
)

REM Activate virtual environment and install dependencies
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ Failed to install backend dependencies
    pause
    exit /b 1
)
call venv\Scripts\deactivate.bat
cd ..
echo ✅ Backend dependencies installed

REM Setup AI worker
echo 🤖 Setting up AI worker...
cd ai-worker
if not exist venv (
    python -m venv venv
    echo ✅ Created AI worker virtual environment
) else (
    echo ⚠️  AI worker virtual environment already exists
)

REM Activate virtual environment and install dependencies
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ Failed to install AI worker dependencies
    pause
    exit /b 1
)
call venv\Scripts\deactivate.bat
cd ..
echo ✅ AI worker dependencies installed

echo.
echo 🎉 Setup completed successfully!
echo.
echo Next steps:
echo 1. Edit .env file with your actual configuration values:
echo    - Supabase URL and keys
echo    - DeepSeek API key (see docs/deepseek-setup.md)
echo    - AWS credentials and SQS queue URL
echo.
echo 2. Start the development environment:
echo    npm run dev
echo.
echo 3. Access the application:
echo    - Frontend: http://localhost:3000
echo    - Backend API: http://localhost:8000
echo    - API Docs: http://localhost:8000/docs
echo.
pause
