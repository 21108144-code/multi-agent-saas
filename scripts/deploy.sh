#!/bin/bash

# Deploy Script for Multi-Agent SaaS Platform
# Usage: ./scripts/deploy.sh [environment]
# Environments: staging, production

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
ENVIRONMENT=${1:-production}
BACKEND_IMAGE="multi-agent-saas-backend"
FRONTEND_IMAGE="multi-agent-saas-frontend"
REGISTRY=${DOCKER_REGISTRY:-""}

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Multi-Agent SaaS Platform - Deployment Script          ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Environment: ${ENVIRONMENT}${NC}"
echo ""

# Function to log messages
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check required tools
check_requirements() {
    log "Checking requirements..."
    
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install Docker first."
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed. Please install Docker Compose first."
    fi
    
    log "All requirements satisfied ✓"
}

# Validate environment file
validate_env() {
    log "Validating environment configuration..."
    
    if [ ! -f ".env" ]; then
        error ".env file not found. Please create one from .env.example"
    fi
    
    # Check required variables
    source .env
    
    if [ -z "$GROQ_API_KEY" ]; then
        error "GROQ_API_KEY is not set in .env file"
    fi
    
    if [ -z "$SECRET_KEY" ]; then
        error "SECRET_KEY is not set in .env file"
    fi
    
    if [ "$ENVIRONMENT" = "production" ]; then
        if [ "$SECRET_KEY" = "your-super-secret-key-change-in-production" ]; then
            error "Please change SECRET_KEY from default value for production"
        fi
    fi
    
    log "Environment validation passed ✓"
}

# Run tests before deployment
run_tests() {
    log "Running tests before deployment..."
    
    cd backend
    
    if [ -d "venv" ]; then
        source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null || true
    fi
    
    if command -v pytest &> /dev/null; then
        pytest tests/ -v --tb=short || {
            warning "Some tests failed. Continue anyway? (y/n)"
            read -r response
            if [ "$response" != "y" ]; then
                error "Deployment cancelled due to test failures"
            fi
        }
    else
        warning "pytest not found, skipping tests"
    fi
    
    cd ..
    log "Tests completed ✓"
}

# Build Docker images
build_images() {
    log "Building Docker images..."
    
    # Backend
    log "Building backend image..."
    docker build -t ${BACKEND_IMAGE}:latest -f backend/Dockerfile ./backend
    
    # Frontend
    log "Building frontend image..."
    docker build -t ${FRONTEND_IMAGE}:latest -f frontend/Dockerfile ./frontend
    
    log "Docker images built successfully ✓"
}

# Tag and push images to registry
push_images() {
    if [ -n "$REGISTRY" ]; then
        log "Pushing images to registry: ${REGISTRY}..."
        
        # Tag images
        docker tag ${BACKEND_IMAGE}:latest ${REGISTRY}/${BACKEND_IMAGE}:latest
        docker tag ${FRONTEND_IMAGE}:latest ${REGISTRY}/${FRONTEND_IMAGE}:latest
        
        # Push images
        docker push ${REGISTRY}/${BACKEND_IMAGE}:latest
        docker push ${REGISTRY}/${FRONTEND_IMAGE}:latest
        
        log "Images pushed to registry ✓"
    else
        warning "No DOCKER_REGISTRY set, skipping push"
    fi
}

# Deploy with Docker Compose
deploy_compose() {
    log "Deploying with Docker Compose..."
    
    if [ "$ENVIRONMENT" = "production" ]; then
        docker-compose down --remove-orphans || true
        docker-compose up -d --build
    else
        docker-compose -f docker-compose.dev.yml down --remove-orphans || true
        docker-compose -f docker-compose.dev.yml up -d --build
    fi
    
    log "Docker Compose deployment completed ✓"
}

# Health check after deployment
health_check() {
    log "Running health checks..."
    
    local max_attempts=30
    local attempt=1
    local backend_url="http://localhost:8000/api/v1/health"
    local frontend_url="http://localhost:3000"
    
    # Check backend
    log "Checking backend health..."
    while [ $attempt -le $max_attempts ]; do
        if curl -s "$backend_url" | grep -q "healthy"; then
            log "Backend is healthy ✓"
            break
        fi
        
        if [ $attempt -eq $max_attempts ]; then
            error "Backend health check failed after $max_attempts attempts"
        fi
        
        log "Waiting for backend... (attempt $attempt/$max_attempts)"
        sleep 2
        attempt=$((attempt + 1))
    done
    
    # Check frontend
    attempt=1
    log "Checking frontend health..."
    while [ $attempt -le $max_attempts ]; do
        if curl -s "$frontend_url" > /dev/null 2>&1; then
            log "Frontend is healthy ✓"
            break
        fi
        
        if [ $attempt -eq $max_attempts ]; then
            warning "Frontend health check failed - may still be starting"
            break
        fi
        
        log "Waiting for frontend... (attempt $attempt/$max_attempts)"
        sleep 2
        attempt=$((attempt + 1))
    done
    
    log "Health checks completed ✓"
}

# Display deployment info
display_info() {
    echo ""
    echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║              Deployment Completed Successfully!            ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${BLUE}Access URLs:${NC}"
    echo -e "  Frontend:    ${YELLOW}http://localhost:3000${NC}"
    echo -e "  Backend API: ${YELLOW}http://localhost:8000${NC}"
    echo -e "  API Docs:    ${YELLOW}http://localhost:8000/docs${NC}"
    echo ""
    echo -e "${BLUE}Useful Commands:${NC}"
    echo -e "  View logs:   ${YELLOW}docker-compose logs -f${NC}"
    echo -e "  Stop:        ${YELLOW}docker-compose down${NC}"
    echo -e "  Restart:     ${YELLOW}docker-compose restart${NC}"
    echo ""
}

# Cleanup function
cleanup() {
    log "Cleaning up old images and containers..."
    
    # Remove dangling images
    docker image prune -f
    
    # Remove stopped containers
    docker container prune -f
    
    log "Cleanup completed ✓"
}

# Main deployment flow
main() {
    echo ""
    
    # Pre-deployment checks
    check_requirements
    validate_env
    
    # Optional: Run tests
    if [ "$SKIP_TESTS" != "true" ]; then
        run_tests
    else
        warning "Skipping tests (SKIP_TESTS=true)"
    fi
    
    # Build and deploy
    build_images
    
    # Push to registry if configured
    push_images
    
    # Deploy
    deploy_compose
    
    # Post-deployment
    health_check
    
    # Optional cleanup
    if [ "$CLEANUP" = "true" ]; then
        cleanup
    fi
    
    # Display info
    display_info
}

# Handle script arguments
case "$1" in
    --help|-h)
        echo "Usage: ./deploy.sh [environment] [options]"
        echo ""
        echo "Environments:"
        echo "  staging     Deploy to staging environment"
        echo "  production  Deploy to production environment (default)"
        echo ""
        echo "Environment Variables:"
        echo "  SKIP_TESTS=true      Skip running tests before deployment"
        echo "  CLEANUP=true         Clean up old Docker images after deployment"
        echo "  DOCKER_REGISTRY=url  Push images to specified registry"
        echo ""
        echo "Examples:"
        echo "  ./deploy.sh production"
        echo "  SKIP_TESTS=true ./deploy.sh staging"
        echo "  DOCKER_REGISTRY=ghcr.io/myuser ./deploy.sh production"
        exit 0
        ;;
    *)
        main
        ;;
esac
