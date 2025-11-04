"""
FastAPI Integration Example

Shows how to integrate CloudflaredTunnelService with a FastAPI application.
Provides REST API endpoints for tunnel management.
"""

from fastapi import FastAPI
from cloudflared_cycler import CloudflaredTunnelService
from cloudflared_cycler.fastapi_router import create_tunnel_router
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="My App with Cloudflared Tunnel",
    description="Example FastAPI app with integrated tunnel management",
    version="1.0.0"
)

# Initialize tunnel service from environment variables
# Set these in .env or environment:
# CLOUDFLARED_TUNNEL_ENABLED=true
# CLOUDFLARED_TUNNEL_PORT=8000
# CLOUDFLARED_REDIS_URL=redis://localhost:6379/0 (optional)
tunnel_service = CloudflaredTunnelService.from_env()

# Create and include tunnel management router
tunnel_router = create_tunnel_router(
    service_instance=tunnel_service,
    prefix="/admin/tunnel",
    tags=["Tunnel Management"]
)
app.include_router(tunnel_router)


# Your application endpoints
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Hello World",
        "tunnel_enabled": tunnel_service.enabled,
        "tunnel_url": tunnel_service.get_tunnel_url()
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "tunnel_status": tunnel_service.get_status()
    }


# Startup event to start tunnel automatically
@app.on_event("startup")
async def startup_event():
    """Start tunnel on application startup."""
    if tunnel_service.enabled:
        logger.info("Starting cloudflared tunnel on application startup...")
        success, url, error = tunnel_service.start_tunnel()

        if success:
            logger.info(f"✅ Tunnel started: {url}")
            logger.info(f"   Your API is now accessible via: {url}")
        else:
            logger.warning(f"⚠️ Failed to start tunnel: {error}")
    else:
        logger.info("Tunnel management is disabled")


# Shutdown event to stop tunnel
@app.on_event("shutdown")
async def shutdown_event():
    """Stop tunnel on application shutdown."""
    if tunnel_service.enabled and tunnel_service.is_tunnel_running():
        logger.info("Stopping cloudflared tunnel on application shutdown...")
        tunnel_service.stop_tunnel()
        logger.info("✅ Tunnel stopped")


if __name__ == "__main__":
    import uvicorn

    # Run the application
    # The tunnel will start automatically via the startup event
    uvicorn.run(app, host="0.0.0.0", port=8000)

    # API Documentation available at:
    # - http://localhost:8000/docs (Swagger UI)
    # - http://localhost:8000/redoc (ReDoc)
    #
    # Tunnel Management Endpoints:
    # - GET  /admin/tunnel/status   - Get tunnel status
    # - POST /admin/tunnel/start    - Start tunnel
    # - POST /admin/tunnel/stop     - Stop tunnel
    # - POST /admin/tunnel/restart  - Restart tunnel
    # - GET  /admin/tunnel/url      - Get tunnel URL
    # - GET  /admin/tunnel/health   - Health check
