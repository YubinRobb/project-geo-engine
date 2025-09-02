#!/bin/bash

# =============================================================================
# GEO-Engine Development Start Script
# =============================================================================

set -e

echo "🚀 Starting GEO-Engine development environment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

# Check if .env exists
check_environment() {
    if [ ! -f .env ]; then
        print_error ".env file not found. Please run setup first:"
        echo "  ./scripts/setup.sh"
        exit 1
    fi
    
    print_success "Environment file found"
}

# Check if dependencies are installed
check_dependencies() {
    print_status "Checking dependencies..."
    
    # Check frontend dependencies
    if [ ! -d "frontend/node_modules" ]; then
        print_error "Frontend dependencies not installed. Please run:"
        echo "  cd frontend && npm install"
        exit 1
    fi
    
    # Check backend virtual environment
    if [ ! -d "backend/venv" ]; then
        print_error "Backend virtual environment not found. Please run:"
        echo "  cd backend && python -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
        exit 1
    fi
    
    print_success "Dependencies check passed"
}

# Function to check if port is available
check_port() {
    local port=$1
    local service=$2
    
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null ; then
        print_warning "Port $port is already in use (needed for $service)"
        print_status "Attempting to find process using port $port..."
        lsof -Pi :$port -sTCP:LISTEN
        echo ""
        read -p "Do you want to continue anyway? (y/N): " -n 1 -r
        echo ""
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
}

# Check required ports
check_ports() {
    print_status "Checking required ports..."
    check_port 3000 "Frontend (Next.js)"
    check_port 8000 "Backend (FastAPI)"
    print_success "Port check completed"
}

# Start development servers
start_development() {
    print_status "Starting development servers..."
    
    # Check if concurrently is available
    if ! command -v npx &> /dev/null; then
        print_error "npx not found. Please install Node.js and npm."
        exit 1
    fi
    
    # Start all services using npm script
    print_success "Starting frontend and backend servers..."
    echo ""
    echo "🌐 Frontend will be available at: http://localhost:3000"
    echo "🔧 Backend API will be available at: http://localhost:8000"
    echo "📚 API Documentation will be available at: http://localhost:8000/docs"
    echo ""
    echo "Press Ctrl+C to stop all services"
    echo ""
    
    # Use npm run dev which uses concurrently to start both services
    npm run dev
}

# Alternative function to start services individually
start_individual_services() {
    print_status "Starting services individually..."
    
    # Function to start backend
    start_backend() {
        print_status "Starting backend server..."
        cd backend
        source venv/bin/activate
        python main.py
    }
    
    # Function to start frontend
    start_frontend() {
        print_status "Starting frontend server..."
        cd frontend
        npm run dev
    }
    
    # Start backend in background
    start_backend &
    BACKEND_PID=$!
    
    # Wait a moment for backend to start
    sleep 3
    
    # Start frontend in background
    start_frontend &
    FRONTEND_PID=$!
    
    # Function to cleanup on exit
    cleanup() {
        print_status "Stopping services..."
        kill $BACKEND_PID 2>/dev/null || true
        kill $FRONTEND_PID 2>/dev/null || true
        print_success "Services stopped"
        exit 0
    }
    
    # Set trap to cleanup on script exit
    trap cleanup SIGINT SIGTERM
    
    # Wait for processes
    wait $BACKEND_PID $FRONTEND_PID
}

# Show help
show_help() {
    echo "GEO-Engine Development Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -h, --help     Show this help message"
    echo "  --individual   Start services individually (alternative to concurrently)"
    echo "  --check-only   Only run checks without starting services"
    echo ""
    echo "Examples:"
    echo "  $0                    # Start all services with concurrently"
    echo "  $0 --individual       # Start services individually"
    echo "  $0 --check-only       # Run checks only"
}

# Main function
main() {
    local individual_mode=false
    local check_only=false
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            --individual)
                individual_mode=true
                shift
                ;;
            --check-only)
                check_only=true
                shift
                ;;
            *)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    echo "🔧 GEO-Engine Development Environment"
    echo "====================================="
    echo ""
    
    # Run checks
    check_environment
    check_dependencies
    check_ports
    
    if [ "$check_only" = true ]; then
        print_success "All checks passed. Ready to start development!"
        exit 0
    fi
    
    # Start services
    if [ "$individual_mode" = true ]; then
        start_individual_services
    else
        start_development
    fi
}

# Run main function with all arguments
main "$@"
