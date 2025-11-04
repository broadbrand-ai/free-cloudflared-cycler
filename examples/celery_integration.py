"""
Celery Integration Example

Shows how to integrate CloudflaredTunnelService with Celery for
background tunnel monitoring and automatic health checks.
"""

from celery import Celery
from celery.schedules import schedule
from cloudflared_cycler.celery_tasks import register_celery_beat_schedule
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create Celery app
app = Celery(
    'my_app',
    broker=os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
)

# Configure Celery
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    worker_prefetch_multiplier=1,
)

# Register cloudflared tunnel health check to run every 5 minutes
register_celery_beat_schedule(app, schedule_interval_seconds=300)

# Or manually configure the schedule:
app.conf.beat_schedule = {
    # Tunnel health check every 5 minutes
    'check-tunnel-health': {
        'task': 'cloudflared.check_tunnel_health',
        'schedule': schedule(run_every=300),  # 5 minutes
        'kwargs': {
            'port': 8000,
            'redis_url': os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
            'enabled': True
        },
        'options': {
            'queue': 'default',
            'expires': 60
        }
    },

    # Ensure tunnel is running on startup (runs once at startup)
    'ensure-tunnel-running-startup': {
        'task': 'cloudflared.ensure_tunnel_running',
        'schedule': schedule(run_every=3600),  # Check every hour
        'kwargs': {
            'port': 8000,
            'redis_url': os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
            'enabled': True
        },
        'options': {
            'queue': 'default',
            'expires': 60
        }
    }
}


# Example: Manual task execution
@app.task(name='my_app.example_task')
def example_task():
    """Example task that uses the tunnel."""
    from cloudflared_cycler.celery_tasks import get_tunnel_status

    # Get current tunnel status
    status = get_tunnel_status.delay(
        port=8000,
        redis_url=os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    ).get()

    logger.info(f"Tunnel status: {status}")

    if status.get('running'):
        tunnel_url = status.get('url')
        logger.info(f"Tunnel is running at: {tunnel_url}")
        # Do something with the tunnel URL
        # e.g., send webhooks, notify external services, etc.
    else:
        logger.warning("Tunnel is not running")

    return status


if __name__ == "__main__":
    """
    To run this example:

    1. Start Redis (required for Celery):
       docker run -d -p 6379:6379 redis:alpine

    2. Start Celery worker:
       celery -A celery_integration worker --loglevel=info

    3. Start Celery Beat (scheduler):
       celery -A celery_integration beat --loglevel=info

    4. Monitor with Flower (optional):
       celery -A celery_integration flower

    The tunnel health check will run automatically every 5 minutes.
    If the tunnel goes down, it will automatically restart.

    Manual task execution:
       python -c "from celery_integration import example_task; example_task.delay()"

    Or trigger tunnel restart manually:
       from cloudflared_cycler.celery_tasks import restart_tunnel
       result = restart_tunnel.delay(port=8000, redis_url='redis://localhost:6379/0')
       print(result.get())
    """
    print(__doc__)
