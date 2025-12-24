#!/bin/bash
# ============================================
# Multi-Agent SaaS - Test Runner Script
# ============================================
#
# Run all tests for backend and frontend
#
# Usage: ./scripts/run_tests.sh [backend|frontend|all]
#
# ============================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}Multi-Agent SaaS - Test Runner${NC}"
echo -e "${GREEN}============================================${NC}"

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Parse arguments
TARGET=${1:-all}

run_backend_tests() {
    echo -e "\n${YELLOW}Running Backend Tests...${NC}\n"
    cd "$PROJECT_DIR/backend"
    
    # Check if virtual environment exists
    if [ -d "venv" ]; then
        source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null
    fi
    
    # Install test dependencies
    pip install -q pytest pytest-asyncio pytest-cov httpx
    
    # Run tests with coverage
    python -m pytest tests/ -v --cov=app --cov-report=term-missing --cov-report=html
    
    echo -e "\n${GREEN}✓ Backend tests completed!${NC}"
    echo -e "Coverage report: ${PROJECT_DIR}/backend/htmlcov/index.html"
}

run_frontend_tests() {
    echo -e "\n${YELLOW}Running Frontend Tests...${NC}\n"
    cd "$PROJECT_DIR/frontend"
    
    # Check if node_modules exists
    if [ ! -d "node_modules" ]; then
        echo "Installing dependencies..."
        npm install
    fi
    
    # Run tests
    npm test -- --passWithNoTests --coverage
    
    echo -e "\n${GREEN}✓ Frontend tests completed!${NC}"
}

run_lint() {
    echo -e "\n${YELLOW}Running Linters...${NC}\n"
    
    # Backend linting
    echo "Linting backend..."
    cd "$PROJECT_DIR/backend"
    pip install -q ruff black
    ruff check . || true
    black --check . || true
    
    # Frontend linting
    echo "Linting frontend..."
    cd "$PROJECT_DIR/frontend"
    npm run lint || true
    
    echo -e "\n${GREEN}✓ Linting completed!${NC}"
}

# Execute based on target
case $TARGET in
    backend)
        run_backend_tests
        ;;
    frontend)
        run_frontend_tests
        ;;
    lint)
        run_lint
        ;;
    all)
        run_lint
        run_backend_tests
        run_frontend_tests
        ;;
    *)
        echo -e "${RED}Unknown target: $TARGET${NC}"
        echo "Usage: ./run_tests.sh [backend|frontend|lint|all]"
        exit 1
        ;;
esac

echo -e "\n${GREEN}============================================${NC}"
echo -e "${GREEN}All tests completed successfully!${NC}"
echo -e "${GREEN}============================================${NC}"
