# ============================================
# Frontend - React SPA - Multi-Stage Build
# ============================================

# Stage 1: Builder
# ============================================
FROM node:18-alpine as builder

WORKDIR /build

# Install dependencies
COPY package.json package-lock.json ./
RUN npm ci

# Copy source and build
COPY . .
RUN npm run build

# Stage 2: Runtime (NGINX)
# ============================================
FROM nginx:1.24-alpine

# Remove default NGINX config
RUN rm /etc/nginx/conf.d/default.conf

# Copy custom NGINX config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy built React app from builder
COPY --from=builder /build/dist /usr/share/nginx/html

# Create non-root user for NGINX
# Note: NGINX default already runs as 'nginx' user in alpine
# Just ensure safety

# Health check
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=3 \
  CMD wget -q -O- http://localhost/health || exit 1

# Expose port
EXPOSE 80

# Run NGINX
CMD ["nginx", "-g", "daemon off;"]
