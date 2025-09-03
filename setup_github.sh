#!/bin/bash

# ZOE AI Life Coach - Quick Setup Script for GitHub Repository

echo "🌟 ZOE AI Life Coach - GitHub Repository Setup 🌟"
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if git is installed
if ! command -v git &> /dev/null; then
    print_error "Git is not installed. Please install Git first."
    exit 1
fi

print_status "Git is installed"

# Initialize git repository if not already initialized
if [ ! -d ".git" ]; then
    print_info "Initializing Git repository..."
    git init
    print_status "Git repository initialized"
else
    print_status "Git repository already exists"
fi

# Create .gitignore if it doesn't exist
if [ ! -f ".gitignore" ]; then
    print_info "Creating .gitignore file..."
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual Environment
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# Database
*.db
*.sqlite
*.sqlite3
zoe_life_coach.db

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db

# Temporary files
*.tmp
*.temp

# Redis
dump.rdb

# Celery
celerybeat-schedule*

# Local development
.pytest_cache/
.coverage
htmlcov/

# Secrets (should use GitHub Secrets instead)
.env.local
.env.production

# Deployment
deploy/
EOF
    print_status ".gitignore file created"
else
    print_status ".gitignore file already exists"
fi

# Add all files to git
print_info "Adding files to Git..."
git add .

# Commit changes
print_info "Committing changes..."
git commit -m "Initial commit: ZOE AI Life Coach with CI/CD pipeline" || git commit -m "Update: ZOE AI Life Coach deployment configuration"

print_status "Changes committed to Git"

# Instructions for GitHub setup
echo ""
echo "🚀 Next Steps for GitHub Deployment:"
echo "====================================="
echo ""
print_info "1. Create a new repository on GitHub:"
echo "   - Go to https://github.com/Rajanm001"
echo "   - Click 'New Repository'"
echo "   - Name it 'Life-Coach' or similar"
echo "   - Don't initialize with README (we already have files)"
echo ""

print_info "2. Add GitHub remote (replace with your repository URL):"
echo "   git remote add origin https://github.com/Rajanm001/Life-Coach.git"
echo ""

print_info "3. Push to GitHub:"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""

print_info "4. Set up GitHub Secrets (Required for CI/CD):"
echo "   Go to: Settings > Secrets and variables > Actions"
echo "   Add these secrets:"
echo "   - OPENAI_API_KEY"
echo "   - ANTHROPIC_API_KEY"
echo "   - GROQ_API_KEY"
echo "   - TELEGRAM_BOT_TOKEN"
echo "   - SECRET_KEY"
echo "   - JWT_SECRET_KEY"
echo "   - FTP_SERVER"
echo "   - FTP_USERNAME"
echo "   - FTP_PASSWORD"
echo ""

print_info "5. Get InfinityFree hosting (if you haven't already):"
echo "   - Sign up at https://infinityfree.net"
echo "   - Create a new website"
echo "   - Get FTP credentials from control panel"
echo ""

print_warning "6. Important Files Created:"
echo "   - .github/workflows/deploy.yml (CI/CD pipeline)"
echo "   - requirements.txt (Python dependencies)"
echo "   - DEPLOYMENT_GUIDE.md (Detailed instructions)"
echo "   - production_start.py (Production startup script)"
echo "   - Dockerfile (Container support)"
echo "   - docker-compose.yml (Multi-service deployment)"
echo ""

print_status "Setup completed! Your repository is ready for GitHub."
echo ""
print_info "Run these commands to push to GitHub:"
echo "git remote add origin https://github.com/Rajanm001/YOUR_REPO_NAME.git"
echo "git branch -M main"
echo "git push -u origin main"
echo ""
print_status "After pushing, the CI/CD pipeline will automatically deploy to InfinityFree!"
