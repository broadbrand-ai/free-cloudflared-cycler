"""
Standalone Usage Example

Shows how to use CloudflaredTunnelService directly without any framework.
Perfect for simple scripts and testing.
"""

import time
import logging
from cloudflared_cycler import CloudflaredTunnelService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Example of direct service usage."""

    # Example 1: Basic usage without Redis
    print("=" * 60)
    print("Example 1: Basic tunnel without Redis")
    print("=" * 60)

    service = CloudflaredTunnelService(
        port=8000,
        enabled=True
    )

    # Start tunnel
    success, url, error = service.start_tunnel()

    if success:
        print(f"✅ Tunnel started: {url}")
        print(f"   Expose your local service at http://localhost:{service.port}")
        print(f"   It's now accessible via: {url}")
    else:
        print(f"❌ Failed to start tunnel: {error}")
        return

    # Check status
    status = service.get_status()
    print(f"\n📊 Tunnel Status:")
    print(f"   Running: {status['running']}")
    print(f"   URL: {status['url']}")
    print(f"   Port: {status['port']}")

    # Keep tunnel running for 30 seconds
    print(f"\n⏳ Keeping tunnel alive for 30 seconds...")
    time.sleep(30)

    # Stop tunnel
    service.stop_tunnel()
    print("✅ Tunnel stopped")

    print("\n" + "=" * 60)
    print("Example 2: Tunnel with Redis integration")
    print("=" * 60)

    # Example 2: With Redis for distributed access
    service_with_redis = CloudflaredTunnelService(
        port=8000,
        enabled=True,
        redis_url="redis://localhost:6379/0",  # Your Redis URL
        redis_key="my_tunnel:url",
        redis_ttl=3600  # 1 hour
    )

    success, url, error = service_with_redis.start_tunnel()

    if success:
        print(f"✅ Tunnel started with Redis: {url}")
        print(f"   URL stored in Redis key: my_tunnel:url")
        print(f"   Other processes can retrieve the URL from Redis")

        # Get URL from Redis
        cached_url = service_with_redis.get_tunnel_url()
        print(f"   Retrieved from Redis: {cached_url}")
    else:
        print(f"❌ Failed to start tunnel: {error}")

    # Cleanup
    time.sleep(5)
    service_with_redis.stop_tunnel()
    print("✅ Tunnel stopped")

    print("\n" + "=" * 60)
    print("Example 3: Using environment variables")
    print("=" * 60)

    # Example 3: Create from environment variables
    # Set these in your shell:
    # export CLOUDFLARED_TUNNEL_ENABLED=true
    # export CLOUDFLARED_TUNNEL_PORT=8000
    # export CLOUDFLARED_REDIS_URL=redis://localhost:6379/0

    service_from_env = CloudflaredTunnelService.from_env()
    print(f"Service created from environment:")
    print(f"   Enabled: {service_from_env.enabled}")
    print(f"   Port: {service_from_env.port}")
    print(f"   Redis configured: {service_from_env.redis_url is not None}")


if __name__ == "__main__":
    main()
