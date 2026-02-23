#!/bin/bash

# ============================================
# ClassyBites - Docker Image Builder
# ============================================
#
# Builds Docker images for all services with proper tagging
# Usage: ./scripts/docker-build.sh [version] [registry]
#
# Examples:
#   ./scripts/docker-build.sh 1.0.0              # Build with local names
#   ./scripts/docker-build.sh 1.0.0 myregistry   # Build with registry prefix
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Configuration
VERSION="${1:-latest}"
REGISTRY="${2:-}"
REGISTRY_PREFIX=""

if [ -n "$REGISTRY" ]; then
    REGISTRY_PREFIX="${REGISTRY}/"
fi

# Image names
MENU_SERVICE_IMAGE="${REGISTRY_PREFIX}classybites/menu-service:${VERSION}"
ORDER_SERVICE_IMAGE="${REGISTRY_PREFIX}classybites/order-service:${VERSION}"
FRONTEND_IMAGE="${REGISTRY_PREFIX}classybites/frontend:${VERSION}"
GATEWAY_IMAGE="${REGISTRY_PREFIX}classybites/gateway:${VERSION}"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

# ============================================
# Main Build Function
# ============================================

cd "$PROJECT_ROOT"

log_info "Building ClassyBites Docker Images"
log_info "Version: ${VERSION}"
log_info "Registry: ${REGISTRY:-local}"
echo ""

# Build menu-service
log_info "Building menu-service..."
docker build \
    --build-arg VERSION="${VERSION}" \
    -t "${MENU_SERVICE_IMAGE}" \
    -t "${REGISTRY_PREFIX}classybites/menu-service:latest" \
    backend/menu-service || log_error "Failed to build menu-service"
log_info "✓ menu-service built successfully"

# Build order-service
log_info "Building order-service..."
docker build \
    --build-arg VERSION="${VERSION}" \
    -t "${ORDER_SERVICE_IMAGE}" \
    -t "${REGISTRY_PREFIX}classybites/order-service:latest" \
    backend/order-service || log_error "Failed to build order-service"
log_info "✓ order-service built successfully"

# Build frontend
log_info "Building frontend..."
docker build \
    --build-arg VERSION="${VERSION}" \
    -t "${FRONTEND_IMAGE}" \
    -t "${REGISTRY_PREFIX}classybites/frontend:latest" \
    frontend || log_error "Failed to build frontend"
log_info "✓ frontend built successfully"

# Build gateway
log_info "Building gateway..."
docker build \
    --build-arg VERSION="${VERSION}" \
    -t "${GATEWAY_IMAGE}" \
    -t "${REGISTRY_PREFIX}classybites/gateway:latest" \
    gateway || log_error "Failed to build gateway"
log_info "✓ gateway built successfully"

echo ""
log_info "All images built successfully!"
echo ""
echo "Built images:"
echo "  ${MENU_SERVICE_IMAGE}"
echo "  ${ORDER_SERVICE_IMAGE}"
echo "  ${FRONTEND_IMAGE}"
echo "  ${GATEWAY_IMAGE}"
echo ""

# Show image sizes
log_info "Image sizes:"
docker images | grep "classybites" | grep "${VERSION}"
