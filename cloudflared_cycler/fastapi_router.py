"""
FastAPI Router for Cloudflared Tunnel Management

Optional FastAPI integration providing REST API endpoints for tunnel control.
Can be included in any FastAPI application.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def create_tunnel_router(
    service_instance: Optional["CloudflaredTunnelService"] = None,
    prefix: str = "/admin/tunnel",
    tags: list = None
) -> APIRouter:
    """
    Create FastAPI router for tunnel management.

    Example usage:
        from fastapi import FastAPI
        from cloudflared_cycler import CloudflaredTunnelService
        from cloudflared_cycler.fastapi_router import create_tunnel_router

        app = FastAPI()
        service = CloudflaredTunnelService.from_env()
        router = create_tunnel_router(service)
        app.include_router(router)

    Args:
        service_instance: Optional pre-configured service instance.
                         If None, creates from environment variables.
        prefix: URL prefix for router (default: /admin/tunnel)
        tags: OpenAPI tags (default: ["Tunnel Management"])

    Returns:
        FastAPI APIRouter instance
    """
    from .service import CloudflaredTunnelService

    if tags is None:
        tags = ["Tunnel Management"]

    router = APIRouter(prefix=prefix, tags=tags)

    # Use provided instance or create from env
    service = service_instance or CloudflaredTunnelService.from_env()

    @router.get("/status")
    async def get_tunnel_status() -> Dict[str, Any]:
        """
        Get current tunnel status.

        Returns:
            Tunnel status including URL, running state, and configuration
        """
        try:
            status = service.get_status()
            return {
                "success": True,
                "data": status
            }
        except Exception as e:
            logger.error(f"Failed to get tunnel status: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get tunnel status: {str(e)}"
            )

    @router.post("/start")
    async def start_tunnel() -> Dict[str, Any]:
        """
        Start the cloudflared tunnel.

        Returns:
            Success status and tunnel URL
        """
        try:
            if not service.enabled:
                raise HTTPException(
                    status_code=400,
                    detail="Tunnel management is disabled in this environment"
                )

            success, url, error = service.start_tunnel()

            if success:
                return {
                    "success": True,
                    "message": "Tunnel started successfully",
                    "data": {"url": url}
                }
            else:
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to start tunnel: {error}"
                )

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to start tunnel: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to start tunnel: {str(e)}"
            )

    @router.post("/stop")
    async def stop_tunnel() -> Dict[str, Any]:
        """
        Stop the cloudflared tunnel.

        Returns:
            Success status
        """
        try:
            if not service.enabled:
                raise HTTPException(
                    status_code=400,
                    detail="Tunnel management is disabled in this environment"
                )

            success = service.stop_tunnel()

            if success:
                return {
                    "success": True,
                    "message": "Tunnel stopped successfully"
                }
            else:
                raise HTTPException(
                    status_code=500,
                    detail="Failed to stop tunnel"
                )

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to stop tunnel: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to stop tunnel: {str(e)}"
            )

    @router.post("/restart")
    async def restart_tunnel() -> Dict[str, Any]:
        """
        Restart the cloudflared tunnel.

        Returns:
            Success status and new tunnel URL
        """
        try:
            if not service.enabled:
                raise HTTPException(
                    status_code=400,
                    detail="Tunnel management is disabled in this environment"
                )

            success, url, error = service.restart_tunnel()

            if success:
                return {
                    "success": True,
                    "message": "Tunnel restarted successfully",
                    "data": {"url": url}
                }
            else:
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to restart tunnel: {error}"
                )

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to restart tunnel: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to restart tunnel: {str(e)}"
            )

    @router.get("/url")
    async def get_tunnel_url() -> Dict[str, Any]:
        """
        Get current tunnel URL.

        Returns:
            Current tunnel URL or null if not available
        """
        try:
            url = service.get_tunnel_url()
            return {
                "success": True,
                "data": {
                    "url": url,
                    "enabled": service.enabled
                }
            }
        except Exception as e:
            logger.error(f"Failed to get tunnel URL: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get tunnel URL: {str(e)}"
            )

    @router.get("/health")
    async def tunnel_health_check() -> Dict[str, Any]:
        """
        Quick health check for tunnel.

        Returns:
            Health status (healthy/unhealthy/disabled)
        """
        try:
            if not service.enabled:
                return {
                    "status": "disabled",
                    "message": "Tunnel management is disabled"
                }

            is_running = service.is_tunnel_running()
            url = service.get_tunnel_url()

            if is_running and url:
                return {
                    "status": "healthy",
                    "url": url
                }
            else:
                return {
                    "status": "unhealthy",
                    "message": "Tunnel is not running or URL unavailable"
                }

        except Exception as e:
            logger.error(f"Tunnel health check failed: {e}", exc_info=True)
            return {
                "status": "error",
                "message": str(e)
            }

    return router
