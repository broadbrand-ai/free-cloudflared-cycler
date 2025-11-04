"""
Celery Tasks for Cloudflared Tunnel Management

Optional Celery integration for background tunnel health monitoring.
Provides tasks for periodic health checks and auto-restart.
"""

from celery import shared_task
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


@shared_task(name="cloudflared.check_tunnel_health")
def check_tunnel_health(
    port: int = 8000,
    redis_url: str = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Check tunnel health and restart if needed.

    Runs periodically via Celery Beat to ensure tunnel stays alive.

    Args:
        port: Local port exposed by tunnel
        redis_url: Optional Redis URL for distributed state
        **kwargs: Additional arguments for CloudflaredTunnelService

    Returns:
        Dict with health check result
    """
    from .service import CloudflaredTunnelService

    # Create service instance
    service = CloudflaredTunnelService(port=port, redis_url=redis_url, **kwargs)

    # Skip if tunnel management is disabled
    if not service.enabled:
        logger.debug("Tunnel management disabled, skipping health check")
        return {"status": "disabled"}

    # Check if tunnel is running
    is_running = service.is_tunnel_running()
    tunnel_url = service.get_tunnel_url()

    if is_running and tunnel_url:
        logger.info(f"✅ Tunnel health check: Running ({tunnel_url})")
        return {
            "status": "healthy",
            "url": tunnel_url,
            "action": "none"
        }

    # Tunnel is down or URL missing - restart it
    logger.warning("⚠️ Tunnel is down or URL missing, restarting...")

    success, url, error = service.restart_tunnel()

    if success:
        logger.info(f"✅ Tunnel restarted successfully: {url}")
        return {
            "status": "restarted",
            "url": url,
            "action": "restart"
        }
    else:
        logger.error(f"❌ Failed to restart tunnel: {error}")
        return {
            "status": "failed",
            "error": error,
            "action": "restart_failed"
        }


@shared_task(name="cloudflared.ensure_tunnel_running")
def ensure_tunnel_running(
    port: int = 8000,
    redis_url: str = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Ensure tunnel is running, start if not.

    Can be called manually or on application startup.

    Args:
        port: Local port exposed by tunnel
        redis_url: Optional Redis URL for distributed state
        **kwargs: Additional arguments for CloudflaredTunnelService

    Returns:
        Dict with operation result
    """
    from .service import CloudflaredTunnelService

    service = CloudflaredTunnelService(port=port, redis_url=redis_url, **kwargs)

    if not service.enabled:
        return {"status": "disabled"}

    if service.is_tunnel_running():
        url = service.get_tunnel_url()
        logger.info(f"Tunnel already running: {url}")
        return {"status": "already_running", "url": url}

    # Start tunnel
    success, url, error = service.start_tunnel()

    if success:
        logger.info(f"✅ Tunnel started: {url}")
        return {"status": "started", "url": url}
    else:
        logger.error(f"❌ Failed to start tunnel: {error}")
        return {"status": "failed", "error": error}


@shared_task(name="cloudflared.restart_tunnel")
def restart_tunnel(
    port: int = 8000,
    redis_url: str = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Manually restart the tunnel.

    Can be called via API endpoint for admin control.

    Args:
        port: Local port exposed by tunnel
        redis_url: Optional Redis URL for distributed state
        **kwargs: Additional arguments for CloudflaredTunnelService

    Returns:
        Dict with restart result
    """
    from .service import CloudflaredTunnelService

    service = CloudflaredTunnelService(port=port, redis_url=redis_url, **kwargs)

    if not service.enabled:
        return {"status": "disabled"}

    logger.info("Manual tunnel restart requested")

    success, url, error = service.restart_tunnel()

    if success:
        logger.info(f"✅ Tunnel restarted: {url}")
        return {"status": "success", "url": url}
    else:
        logger.error(f"❌ Failed to restart tunnel: {error}")
        return {"status": "error", "error": error}


@shared_task(name="cloudflared.get_tunnel_status")
def get_tunnel_status(
    port: int = 8000,
    redis_url: str = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Get current tunnel status.

    Returns comprehensive tunnel information.

    Args:
        port: Local port exposed by tunnel
        redis_url: Optional Redis URL for distributed state
        **kwargs: Additional arguments for CloudflaredTunnelService

    Returns:
        Dict with tunnel status
    """
    from .service import CloudflaredTunnelService

    service = CloudflaredTunnelService(port=port, redis_url=redis_url, **kwargs)
    return service.get_status()


def register_celery_beat_schedule(app, schedule_interval_seconds: int = 300):
    """
    Register Celery Beat schedule for tunnel health checks.

    Example usage:
        from celery import Celery
        from cloudflared_cycler.celery_tasks import register_celery_beat_schedule

        app = Celery('myapp')
        register_celery_beat_schedule(app, schedule_interval_seconds=300)

    Args:
        app: Celery application instance
        schedule_interval_seconds: Interval between health checks (default: 300s / 5min)
    """
    from celery.schedules import schedule

    # Add to beat schedule
    if not hasattr(app, 'conf') or not hasattr(app.conf, 'beat_schedule'):
        app.conf.beat_schedule = {}

    app.conf.beat_schedule['cloudflared-health-check'] = {
        'task': 'cloudflared.check_tunnel_health',
        'schedule': schedule(run_every=schedule_interval_seconds),
        'options': {
            'queue': 'default',
            'expires': 60
        }
    }

    logger.info(f"Registered Celery Beat task: cloudflared-health-check (every {schedule_interval_seconds}s)")
