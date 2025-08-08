#!/bin/bash

# AI Q&A Service Setup Script
# This script helps set up the entire application with Docker

set -e

echo "🤖 AI Q&A Service Setup Script"
echo "================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ .env file created. Please edit it with your configuration if needed."
else
    echo "✅ .env file already exists"
fi

# Create templates directory if it doesn't exist
if [ ! -d templates ]; then
    echo "📁 Creating templates directory..."
    mkdir -p templates
fi

# Stop any existing containers
echo "🛑 Stopping any existing containers..."
docker-compose down

# Build and start services
echo "🏗️ Building and starting services..."
echo "This may take 10-15 minutes on first run (downloading AI models)..."

docker-compose up --build -d

echo "⏳ Waiting for services to start..."
sleep 30

# Check if services are running
echo "🔍 Checking service status..."

if docker-compose ps | grep -q "Up"; then
    echo "✅ Services are running!"
    echo ""
    echo "🌐 Access your application:"
    echo "   Web Interface: http://localhost:8000"
    echo "   API Docs:      http://localhost:8000/docs"
    echo "   Qdrant UI:     http://localhost:6333/dashboard"
    echo ""
    echo "📋 Service Status:"
    docker-compose ps
    echo ""
    echo "📝 To view logs: docker-compose logs -f"
    echo "🛑 To stop:      docker-compose down"
else
    echo "❌ Some services failed to start. Check logs:"
    docker-compose logs
fi