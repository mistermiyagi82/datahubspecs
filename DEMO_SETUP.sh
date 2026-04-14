#!/bin/bash
# Demo Setup Script for DataHub Specs on Railway
# This script sets up a complete local demo environment with PostgreSQL

set -e

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║         DataHub Specs - Railway Demo Setup                   ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Docker is running
echo -e "${BLUE}[1/5]${NC} Checking Docker..."
if ! docker ps > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi
echo -e "${GREEN}✓${NC} Docker is running"
echo ""

# Build Docker image
echo -e "${BLUE}[2/5]${NC} Building Docker image..."
docker build -t datahubspecs:demo . --quiet
echo -e "${GREEN}✓${NC} Docker image built successfully"
echo ""

# Stop existing containers if running
echo -e "${BLUE}[3/5]${NC} Cleaning up existing containers..."
docker-compose down -v 2>/dev/null || true
echo -e "${GREEN}✓${NC} Ready to start services"
echo ""

# Start services
echo -e "${BLUE}[4/5]${NC} Starting PostgreSQL and application..."
docker-compose up -d
echo -e "${GREEN}✓${NC} Services starting..."
echo ""

# Wait for services
echo -e "${BLUE}[5/5]${NC} Waiting for services to be ready..."
sleep 5

# Test the health endpoint
echo "Testing health endpoint..."
if curl -s http://localhost:5000/health | grep -q "ok"; then
    echo -e "${GREEN}✓${NC} Application is running and responding"
    echo ""
    echo "╔════════════════════════════════════════════════════════════════╗"
    echo "║                   🎉 DEMO IS READY! 🎉                        ║"
    echo "╚════════════════════════════════════════════════════════════════╝"
    echo ""
    echo "📍 ACCESS YOUR APP:"
    echo "   Frontend:     http://localhost:5000"
    echo "   API Docs:     http://localhost:5000/docs"
    echo "   Health:       http://localhost:5000/health"
    echo ""
    echo "🗄️  DATABASE:"
    echo "   Host:         localhost"
    echo "   Port:         5432"
    echo "   User:         datahub"
    echo "   Password:     datahub_password"
    echo "   Database:     datahub"
    echo ""
    echo "🛑 TO STOP THE DEMO:"
    echo "   docker-compose down -v"
    echo ""
    echo "📖 TESTING ENDPOINTS:"
    echo "   curl http://localhost:5000/health"
    echo "   curl http://localhost:5000/"
    echo ""
    echo "📚 DOCUMENTATION:"
    echo "   DEPLOY_NOW.md - Quick deployment guide"
    echo "   ARCHITECTURE.md - System design"
    echo ""
else
    echo -e "${YELLOW}⚠${NC}  Health check not responding yet..."
    echo "   This is normal. Services may still be starting."
    echo "   Try again in a few seconds:"
    echo "   curl http://localhost:5000/health"
    echo ""
    echo "View logs:"
    echo "   docker-compose logs -f"
fi
