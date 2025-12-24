#!/bin/bash
# ============================================
# Multi-Agent SaaS - Local Setup Script
# ============================================
#
# Sets up the development environment
#
# Usage: ./scripts/setup.sh
#
# ============================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}Multi-Agent SaaS - Local Setup${NC}"
echo -e "${GREEN}============================================${NC}"

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Check for required tools
check_requirements() {
    echo -e "\n${YELLOW}Checking requirements...${NC}"
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        echo -e "${RED}Python 3 is not installed. Please install Python 3.11+${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ Python found: $(python3 --version)${NC}"
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        echo -e "${RED}Node.js is not installed. Please install Node.js 18+${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ Node.js found: $(node --version)${NC}"
    
    # Check npm
    if ! command -v npm &> /dev/null; then
        echo -e "${RED}npm is not installed. Please install npm${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ npm found: $(npm --version)${NC}"
}

# Setup backend
setup_backend() {
    echo -e "\n${YELLOW}Setting up backend...${NC}"
    cd "$PROJECT_DIR/backend"
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install dependencies
    echo "Installing Python dependencies..."
    pip install -r requirements.txt
    
    # Create .env file if it doesn't exist
    if [ ! -f ".env" ]; then
        echo "Creating .env file from template..."
        cp "$PROJECT_DIR/.env.example" .env
        echo -e "${YELLOW}⚠ Please update .env with your API keys${NC}"
    fi
    
    # Create chroma data directory
    mkdir -p chroma_data
    
    echo -e "${GREEN}✓ Backend setup completed!${NC}"
}

# Setup frontend
setup_frontend() {
    echo -e "\n${YELLOW}Setting up frontend...${NC}"
    cd "$PROJECT_DIR/frontend"
    
    # Install dependencies
    echo "Installing Node.js dependencies..."
    npm install
    
    # Create .env.local file if it doesn't exist
    if [ ! -f ".env.local" ]; then
        echo "Creating .env.local file..."
        cat > .env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
EOF
        echo -e "${YELLOW}⚠ Please update .env.local with your configuration${NC}"
    fi
    
    echo -e "${GREEN}✓ Frontend setup completed!${NC}"
}

# Print next steps
print_next_steps() {
    echo -e "\n${GREEN}============================================${NC}"
    echo -e "${GREEN}Setup completed successfully!${NC}"
    echo -e "${GREEN}============================================${NC}"
    echo -e "\n${BLUE}Next steps:${NC}"
    echo -e "1. Update ${YELLOW}backend/.env${NC} with your API keys:"
    echo -e "   - GROQ_API_KEY (get from https://console.groq.com)"
    echo -e "   - SUPABASE_URL and keys (optional, from https://supabase.com)"
    echo -e ""
    echo -e "2. Start the backend:"
    echo -e "   ${YELLOW}cd backend && source venv/bin/activate && python main.py${NC}"
    echo -e ""
    echo -e "3. Start the frontend (in a new terminal):"
    echo -e "   ${YELLOW}cd frontend && npm run dev${NC}"
    echo -e ""
    echo -e "4. Or use Docker:"
    echo -e "   ${YELLOW}docker-compose up --build${NC}"
    echo -e ""
    echo -e "5. Open ${BLUE}http://localhost:3000${NC} in your browser"
    echo -e ""
    echo -e "6. API docs available at ${BLUE}http://localhost:8000/docs${NC}"
}

# Main execution
check_requirements
setup_backend
setup_frontend
print_next_steps
