import logging
import logging.config
from contextlib import asynccontextmanager
from datetime import datetime
import json
import os
from typing import Any

from fastapi import FastAPI, Response
from fastapi.responses import JSONResponse
import pythonjsonlogger.jsonlogger

from app.database import Base, engine
from app.routers import *
from app import schemas

# Configure JSON logging
class CustomJsonFormatter(pythonjsonlogger.jsonlogger.JsonFormatter):
    """Custom JSON formatter for structured logging."""
    def add_fields(self, log_record: dict[str, Any], record: logging.LogRecord, message_dict: dict[str, Any]) -> None:
        super().add_fields(log_record, record, message_dict)
        log_record['timestamp'] = datetime.utcnow().isoformat()
        log_record['level'] = record.levelname


# Setup logging
handler = logging.StreamHandler()
handler.setFormatter(CustomJsonFormatter('%(timestamp)s %(level)s %(name)s %(message)s'))

logging.basicConfig(
    level=logging.INFO,
    handlers=[handler],
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle - startup and shutdown."""
    # Startup
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created or verified")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Order service shutting down")


# Initialize FastAPI app
app = FastAPI(
    title="ClassyBites Order Service",
    description="API for managing restaurant orders",
    version="1.0.0",
    lifespan=lifespan
)

# Import and include routers
from app.routers import router

app.include_router(router)


@app.get("/health", response_model=schemas.HealthResponse, tags=["health"])
async def health_check():
    """
    Health check endpoint for load balancers and Kubernetes probes.
    
    Returns:
        HealthResponse: Service health status
    """
    return schemas.HealthResponse(
        status="healthy",
        service="order-service",
        version="1.0.0",
        timestamp=datetime.utcnow()
    )


@app.get("/metrics", tags=["metrics"])
async def metrics():
    """
    Metrics endpoint for Prometheus.
    
    Returns basic application metrics in Prometheus format.
    """
    return Response(
        content="""# HELP order_service_up Order service status
# TYPE order_service_up gauge
order_service_up 1
# HELP order_service_info Service information
# TYPE order_service_info gauge
order_service_info{version="1.0.0",service="order-service"} 1
""",
        media_type="text/plain"
    )


@app.get("/", tags=["root"])
async def root():
    """Root endpoint providing API information."""
    return {
        "service": "order-service",
        "version": "1.0.0",
        "description": "ClassyBites Order Service API",
        "docs_url": "/docs",
        "openapi_url": "/openapi.json",
        "health_url": "/health"
    }


@app.exception_handler(ValueError)
async def value_error_handler(request, exc: ValueError):
    """Handle ValueError with appropriate HTTP response."""
    logger.error(f"Validation error: {str(exc)}")
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8080))
    reload = os.getenv("RELOAD", "false").lower() == "true"
    
    logger.info(f"Starting Order Service on {host}:{port}")
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=reload,
        log_config=None  # Use our custom logging config
    )
