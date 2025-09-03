@echo off
REM ZOE AI Life Coach - Windows Setup Script for GitHub Repository

echo.
echo 🌟 ZOE AI Life Coach - GitHub Repository Setup 🌟
echo ================================================
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Git is not installed. Please install Git first.
    echo Download from: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo ✅ Git is installed

REM Initialize git repository if not already initialized
if not exist ".git" (
    echo ℹ️  Initializing Git repository...
    git init
    echo ✅ Git repository initialized
) else (
    echo ✅ Git repository already exists
)

REM Create .gitignore if it doesn't exist
if not exist ".gitignore" (
    echo ℹ️  Creating .gitignore file...
    (
        echo # Python
        echo __pycache__/
        echo *.py[cod]
        echo *$py.class
        echo *.so
        echo .Python
        echo build/
        echo develop-eggs/
        echo dist/
        echo downloads/
        echo eggs/
        echo .eggs/
        echo lib/
        echo lib64/
        echo parts/
        echo sdist/
        echo var/
        echo wheels/
        echo share/python-wheels/
        echo *.egg-info/
        echo .installed.cfg
        echo *.egg
        echo MANIFEST
        echo.
        echo # Virtual Environment
        echo .env
        echo .venv
        echo env/
        echo venv/
        echo ENV/
        echo env.bak/
        echo venv.bak/
        echo.
        echo # IDEs
        echo .vscode/
        echo .idea/
        echo *.swp
        echo *.swo
        echo *~
        echo.
        echo # Database
        echo *.db
        echo *.sqlite
        echo *.sqlite3
        echo zoe_life_coach.db
        echo.
        echo # Logs
        echo *.log
        echo logs/
        echo.
        echo # OS
        echo .DS_Store
        echo Thumbs.db
        echo.
        echo # Temporary files
        echo *.tmp
        echo *.temp
        echo.
        echo # Redis
        echo dump.rdb
        echo.
        echo # Celery
        echo celerybeat-schedule*
        echo.
        echo # Local development
        echo .pytest_cache/
        echo .coverage
        echo htmlcov/
        echo.
        echo # Secrets ^(should use GitHub Secrets instead^)
        echo .env.local
        echo .env.production
        echo.
        echo # Deployment
        echo deploy/
    ) > .gitignore
    echo ✅ .gitignore file created
) else (
    echo ✅ .gitignore file already exists
)

REM Add all files to git
echo ℹ️  Adding files to Git...
git add .

REM Commit changes
echo ℹ️  Committing changes...
git commit -m "Initial commit: ZOE AI Life Coach with CI/CD pipeline" 2>nul || git commit -m "Update: ZOE AI Life Coach deployment configuration"

echo ✅ Changes committed to Git

echo.
echo 🚀 Next Steps for GitHub Deployment:
echo =====================================
echo.
echo ℹ️  1. Create a new repository on GitHub:
echo    - Go to https://github.com/Rajanm001
echo    - Click 'New Repository'
echo    - Name it 'Life-Coach' or similar
echo    - Don't initialize with README ^(we already have files^)
echo.
echo ℹ️  2. Add GitHub remote ^(replace with your repository URL^):
echo    git remote add origin https://github.com/Rajanm001/Life-Coach.git
echo.
echo ℹ️  3. Push to GitHub:
echo    git branch -M main
echo    git push -u origin main
echo.
echo ℹ️  4. Set up GitHub Secrets ^(Required for CI/CD^):
echo    Go to: Settings ^> Secrets and variables ^> Actions
echo    Add these secrets:
echo    - OPENAI_API_KEY
echo    - ANTHROPIC_API_KEY
echo    - GROQ_API_KEY
echo    - TELEGRAM_BOT_TOKEN
echo    - SECRET_KEY
echo    - JWT_SECRET_KEY
echo    - FTP_SERVER
echo    - FTP_USERNAME
echo    - FTP_PASSWORD
echo.
echo ℹ️  5. Get InfinityFree hosting ^(if you haven't already^):
echo    - Sign up at https://infinityfree.net
echo    - Create a new website
echo    - Get FTP credentials from control panel
echo.
echo ⚠️  6. Important Files Created:
echo    - .github/workflows/deploy.yml ^(CI/CD pipeline^)
echo    - requirements.txt ^(Python dependencies^)
echo    - DEPLOYMENT_GUIDE.md ^(Detailed instructions^)
echo    - production_start.py ^(Production startup script^)
echo    - Dockerfile ^(Container support^)
echo    - docker-compose.yml ^(Multi-service deployment^)
echo.
echo ✅ Setup completed! Your repository is ready for GitHub.
echo.
echo ℹ️  Run these commands to push to GitHub:
echo git remote add origin https://github.com/Rajanm001/YOUR_REPO_NAME.git
echo git branch -M main
echo git push -u origin main
echo.
echo ✅ After pushing, the CI/CD pipeline will automatically deploy to InfinityFree!
echo.
pause
