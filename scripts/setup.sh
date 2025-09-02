#!/bin/bash

# =============================================================================
# GEO-Engine Development Environment Setup Script
# =============================================================================

set -e  # Exit on any error

echo "🚀 Setting up GEO-Engine development environment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed. Please install Node.js 18+ and try again."
        exit 1
    fi
    
    NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$NODE_VERSION" -lt 18 ]; then
        print_error "Node.js version 18+ is required. Current version: $(node --version)"
        exit 1
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.11+ and try again."
        exit 1
    fi
    
    # Check npm
    if ! command -v npm &> /dev/null; then
        print_error "npm is not installed. Please install npm and try again."
        exit 1
    fi
    
    print_success "Prerequisites check passed"
}

# Setup environment file
setup_environment() {
    print_status "Setting up environment configuration..."
    
    if [ ! -f .env ]; then
        if [ -f .env.example ]; then
            cp .env.example .env
            print_success "Created .env file from .env.example"
            print_warning "Please edit .env file with your actual configuration values"
        else
            print_error ".env.example file not found"
            exit 1
        fi
    else
        print_warning ".env file already exists, skipping creation"
    fi
}

# Install root dependencies
install_root_dependencies() {
    print_status "Installing root dependencies..."
    
    if [ -f package.json ]; then
        npm install
        print_success "Root dependencies installed"
    else
        print_error "package.json not found in root directory"
        exit 1
    fi
}

# Setup frontend
setup_frontend() {
    print_status "Setting up frontend (Next.js)..."
    
    if [ -d "frontend" ]; then
        cd frontend
        
        if [ -f package.json ]; then
            npm install
            print_success "Frontend dependencies installed"
        else
            print_error "Frontend package.json not found"
            exit 1
        fi
        
        cd ..
    else
        print_error "Frontend directory not found"
        exit 1
    fi
}

# Setup backend
setup_backend() {
    print_status "Setting up backend (FastAPI)..."
    
    if [ -d "backend" ]; then
        cd backend
        
        # Create virtual environment
        if [ ! -d "venv" ]; then
            python3 -m venv venv
            print_success "Created Python virtual environment"
        else
            print_warning "Virtual environment already exists"
        fi
        
        # Activate virtual environment and install dependencies
        source venv/bin/activate
        
        if [ -f requirements.txt ]; then
            pip install --upgrade pip
            pip install -r requirements.txt
            print_success "Backend dependencies installed"
        else
            print_error "Backend requirements.txt not found"
            exit 1
        fi
        
        deactivate
        cd ..
    else
        print_error "Backend directory not found"
        exit 1
    fi
}

# Setup AI worker
setup_ai_worker() {
    print_status "Setting up AI worker..."
    
    if [ -d "ai-worker" ]; then
        cd ai-worker
        
        # Create virtual environment
        if [ ! -d "venv" ]; then
            python3 -m venv venv
            print_success "Created AI worker virtual environment"
        else
            print_warning "AI worker virtual environment already exists"
        fi
        
        # Activate virtual environment and install dependencies
        source venv/bin/activate
        
        if [ -f requirements.txt ]; then
            pip install --upgrade pip
            pip install -r requirements.txt
            print_success "AI worker dependencies installed"
        else
            print_error "AI worker requirements.txt not found"
            exit 1
        fi
        
        deactivate
        cd ..
    else
        print_error "AI worker directory not found"
        exit 1
    fi
}

# Setup git hooks (if .git exists)
setup_git_hooks() {
    if [ -d ".git" ]; then
        print_status "Setting up git hooks..."
        
        # Install pre-commit if available
        if command -v pre-commit &> /dev/null; then
            pre-commit install
            print_success "Pre-commit hooks installed"
        else
            print_warning "pre-commit not found, skipping git hooks setup"
        fi
    else
        print_warning "Not a git repository, skipping git hooks setup"
    fi
}

# Verify installation
verify_installation() {
    print_status "Verifying installation..."
    
    # Check if all key files exist
    local files_to_check=(
        ".env"
        "frontend/node_modules"
        "backend/venv"
        "ai-worker/venv"
    )
    
    for file in "${files_to_check[@]}"; do
        if [ -e "$file" ]; then
            print_success "✓ $file exists"
        else
            print_error "✗ $file missing"
            return 1
        fi
    done
    
    print_success "Installation verification passed"
}

# Print next steps
print_next_steps() {
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Edit .env file with your actual configuration values:"
    echo "   - Supabase URL and keys"
    echo "   - DeepSeek API key (see docs/deepseek-setup.md)"
    echo "   - AWS credentials and SQS queue URL"
    echo ""
    echo "2. Set up your Supabase database:"
    echo "   ./scripts/setup-database.sh"
    echo ""
    echo "3. Start the development environment:"
    echo "   npm run dev"
    echo ""
    echo "4. Access the application:"
    echo "   - Frontend: http://localhost:3000"
    echo "   - Backend API: http://localhost:8000"
    echo "   - API Docs: http://localhost:8000/docs"
    echo ""
}

# Main execution
main() {
    echo "🔧 GEO-Engine Development Setup"
    echo "================================"
    echo ""
    
    check_prerequisites
    setup_environment
    install_root_dependencies
    setup_frontend
    setup_backend
    setup_ai_worker
    setup_git_hooks
    verify_installation
    print_next_steps
}

# Run main function
main "$@"
