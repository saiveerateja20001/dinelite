# ============================================
# API Gateway - NGINX Reverse Proxy
# ============================================

FROM nginx:1.24-alpine

# Install curl for health checks
RUN apk add --no-cache curl

# Remove default config
RUN rm /etc/nginx/conf.d/default.conf

# Copy gateway configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Health check endpoint
# Returns 200 for simple health check
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=3 \
  CMD curl -f http://localhost/health || exit 1

# Expose port
EXPOSE 80

# Run NGINX
CMD ["nginx", "-g", "daemon off;"]
