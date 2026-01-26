#!/bin/bash
# Setup script for Meeting Notes Bot

set -e

echo "================================"
echo "Meeting Notes Bot - Setup Script"
echo "================================"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

echo -e "${GREEN}Docker found${NC}"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

echo -e "${GREEN}Docker Compose found${NC}"

# Create directories
echo "Creating directories..."
mkdir -p data/chrome-profile
mkdir -p data/qwen-session
mkdir -p shared-data/audio
mkdir -p shared-data/transcripts
mkdir -p shared-data/notes
mkdir -p nginx/ssl

echo -e "${GREEN}Directories created${NC}"

# Copy environment file
if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${YELLOW}Created .env file. Please edit it with your configuration.${NC}"
else
    echo ".env file already exists"
fi

# Build containers
echo ""
echo "Building Docker containers..."
docker-compose build

echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}Setup complete!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run: docker-compose up -d"
echo "3. First-time setup:"
echo "   - Open http://localhost:8001 (Meeting Bot)"
echo "   - Login to Gmail in the browser to save profile"
echo "4. Access the API at http://localhost:8000"
echo ""
echo "To start the services:"
echo "  docker-compose up -d"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f"
echo ""
