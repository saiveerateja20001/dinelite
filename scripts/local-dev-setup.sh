#!/bin/bash

# ============================================
# ClassyBites - Local Docker Compose Setup
# ============================================
#
# This script initializes and starts the local development environment
# Usage: ./scripts/local-dev-setup.sh [start|stop|logs|clean]
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# ============================================
# Functions
# ============================================

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

check_docker() {
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed. Please install Docker first."
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "docker-compose is not installed. Please install Docker Compose first."
    fi
    
    log_info "Docker is available: $(docker --version)"
    log_info "Docker Compose is available: $(docker-compose --version)"
}

check_env_file() {
    if [ ! -f "$PROJECT_ROOT/.env.dev" ]; then
        log_warn ".env.dev not found. Creating from .env.example"
        cp "$PROJECT_ROOT/.env.example" "$PROJECT_ROOT/.env.dev"
        log_info "Created .env.dev - update with your local values if needed"
    fi
}

start_services() {
    log_info "Starting ClassyBites services..."
    
    cd "$PROJECT_ROOT"
    
    # Build images
    log_info "Building Docker images..."
    docker-compose build --no-cache
    
    # Start containers
    log_info "Starting containers..."
    docker-compose up -d
    
    # Wait for services to be healthy
    log_info "Waiting for services to be healthy..."
    sleep 10
    
    # Check health
    log_info "Checking service health..."
    check_health
    
    log_info "${GREEN}All services started successfully!${NC}"
    print_access_info
}

stop_services() {
    log_info "Stopping ClassyBites services..."
    cd "$PROJECT_ROOT"
    docker-compose down
    log_info "Services stopped"
}

check_health() {
    local services=("postgres" "menu-service" "order-service" "gateway" "frontend")
    
    for service in "${services[@]}"; do
        if docker-compose ps "$service" | grep -q "healthy"; then
            log_info "✓ $service is healthy"
        elif docker-compose ps "$service" | grep -q "up"; then
            log_warn "⚠ $service is running but may not be ready yet"
        else
            log_error "✗ $service failed to start"
        fi
    done
}

view_logs() {
    cd "$PROJECT_ROOT"
    docker-compose logs -f
}

clean_all() {
    log_warn "This will remove all containers, volumes, and networks"
    read -p "Are you sure? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cd "$PROJECT_ROOT"
        docker-compose down -v
        log_info "Cleanup complete"
    else
        log_info "Cleanup cancelled"
    fi
}

print_access_info() {
    cat << EOF

${GREEN}================================${NC}
${GREEN}ClassyBites - Local Access Info${NC}
${GREEN}================================${NC}

Frontend:      http://localhost:3000
API Gateway:   http://localhost:8080
Menu Service:  http://localhost:8001
Order Service: http://localhost:8002
PostgreSQL:    localhost:5432

${GREEN}Health Endpoints:${NC}
curl http://localhost:8080/api/menu       # Menu service
curl http://localhost:8080/api/orders     # Order service
curl http://localhost:8080/health         # Gateway
curl http://localhost:3000/health         # Frontend

${GREEN}Useful Commands:${NC}
docker-compose logs -f menu-service       # View menu service logs
docker-compose logs -f order-service      # View order service logs
docker-compose ps                         # View container status
$SCRIPT_DIR/local-dev-setup.sh stop       # Stop all services
$SCRIPT_DIR/local-dev-setup.sh clean      # Remove all data

EOF
}

# ============================================
# Main
# ============================================

cd "$PROJECT_ROOT"

case "${1:-start}" in
    start)
        check_docker
        check_env_file
        start_services
        ;;
    stop)
        stop_services
        ;;
    logs)
        view_logs
        ;;
    clean)
        clean_all
        ;;
    health)
        check_health
        ;;
    *)
        echo "Usage: $0 {start|stop|logs|clean|health}"
        echo ""
        echo "Commands:"
        echo "  start   - Start all services (default)"
        echo "  stop    - Stop all services"
        echo "  logs    - View logs from all services"
        echo "  clean   - Remove all containers and volumes"
        echo "  health  - Check health status of services"
        ;;
esac
