"""
Cloudflare Free Tunnel Management Service

Automatically manages free cloudflared tunnels (trycloudflare.com).
Handles tunnel lifecycle, URL extraction, and health monitoring.
"""

import subprocess
import logging
import re
import os
import time
import select
from typing import Optional, Tuple, Dict, Any

logger = logging.getLogger(__name__)


class CloudflaredTunnelService:
    """
    Manages cloudflared free tunnel lifecycle.

    Features:
    - Start/stop/restart free cloudflared tunnels
    - Extract and store tunnel URLs
    - Health monitoring and auto-restart
    - Optional Redis integration for distributed access
    """

    def __init__(
        self,
        port: int = 8000,
        enabled: bool = True,
        redis_url: Optional[str] = None,
        redis_key: str = "cloudflared:tunnel:url",
        redis_ttl: int = 3600,
        timeout: int = 30
    ):
        """
        Initialize tunnel service.

        Args:
            port: Local port to expose via tunnel
            enabled: Whether tunnel management is enabled
            redis_url: Optional Redis connection URL for storing tunnel URL
            redis_key: Redis key for storing tunnel URL
            redis_ttl: TTL for Redis key in seconds
            timeout: Timeout for tunnel startup in seconds
        """
        self.port = port
        self.enabled = enabled
        self.redis_url = redis_url
        self.redis_key = redis_key
        self.redis_ttl = redis_ttl
        self.timeout = timeout

        self._tunnel_process: Optional[subprocess.Popen] = None
        self._tunnel_url: Optional[str] = None
        self._redis_client = None

        # Initialize Redis client if URL provided
        if redis_url:
            self._init_redis()

    def _init_redis(self):
        """Initialize Redis client."""
        try:
            import redis
            self._redis_client = redis.from_url(self.redis_url, decode_responses=True)
            logger.debug("Redis client initialized successfully")
        except ImportError:
            logger.warning("Redis package not installed. Install with: pip install redis")
            self._redis_client = None
        except Exception as e:
            logger.warning(f"Failed to initialize Redis client: {e}")
            self._redis_client = None

    def is_tunnel_running(self) -> bool:
        """
        Check if tunnel process is running.

        Returns:
            True if tunnel is running, False otherwise
        """
        if self._tunnel_process is None:
            return False

        # Check if process is still alive
        poll_result = self._tunnel_process.poll()
        if poll_result is not None:
            logger.warning(f"Tunnel process terminated with code: {poll_result}")
            self._tunnel_process = None
            return False

        return True

    def start_tunnel(self) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Start cloudflared tunnel.

        Returns:
            Tuple of (success, tunnel_url, error_message)
        """
        if not self.enabled:
            return False, None, "Tunnel management is disabled"

        # Check if already running
        if self.is_tunnel_running():
            logger.info(f"Tunnel already running: {self._tunnel_url}")
            return True, self._tunnel_url, None

        try:
            logger.info(f"Starting cloudflared tunnel for port {self.port}...")

            # Start cloudflared process (detached, non-blocking)
            self._tunnel_process = subprocess.Popen(
                ['cloudflared', 'tunnel', '--url', f'http://localhost:{self.port}'],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,  # Merge stderr to stdout
                universal_newlines=True,
                bufsize=1,
                start_new_session=True  # Detach from parent process
            )

            # Give process a moment to start
            time.sleep(2)

            # Check if process started successfully
            if self._tunnel_process.poll() is not None:
                logger.error("Tunnel process failed to start")
                return False, None, "Tunnel process terminated immediately"

            # Extract tunnel URL from output
            tunnel_url = self._extract_tunnel_url()

            if tunnel_url:
                self._tunnel_url = tunnel_url

                # Store in Redis if available
                if self._redis_client:
                    try:
                        self._redis_client.setex(self.redis_key, self.redis_ttl, tunnel_url)
                        logger.info(f"Stored tunnel URL in Redis with {self.redis_ttl}s TTL")
                    except Exception as e:
                        logger.warning(f"Failed to store tunnel URL in Redis: {e}")

                logger.info(f"✅ Tunnel started successfully: {tunnel_url}")
                return True, tunnel_url, None
            else:
                # Timeout waiting for URL
                self.stop_tunnel()
                return False, None, "Failed to extract tunnel URL from cloudflared output"

        except FileNotFoundError:
            error_msg = "cloudflared not found. Install with: brew install cloudflared (macOS) or see https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/"
            logger.error(error_msg)
            return False, None, error_msg

        except Exception as e:
            error_msg = f"Failed to start tunnel: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.stop_tunnel()
            return False, None, error_msg

    def _extract_tunnel_url(self) -> Optional[str]:
        """
        Extract tunnel URL from cloudflared output.

        Returns:
            Tunnel URL or None if not found
        """
        start_time = time.time()

        while time.time() - start_time < self.timeout:
            # Check if process is still running
            if self._tunnel_process.poll() is not None:
                logger.error("Tunnel process terminated unexpectedly")
                return None

            # Use select to check if data is available (non-blocking)
            readable, _, _ = select.select([self._tunnel_process.stdout], [], [], 0.1)

            if readable:
                try:
                    line = self._tunnel_process.stdout.readline()
                    if not line:
                        time.sleep(0.1)
                        continue

                    logger.debug(f"Tunnel output: {line.strip()}")

                    # Look for tunnel URL in output
                    # Example: "https://random-words-1234.trycloudflare.com"
                    match = re.search(r'https://[\w-]+\.trycloudflare\.com', line)
                    if match:
                        return match.group(0)

                    # Also check for "trycloudflare.com" pattern
                    if "trycloudflare.com" in line.lower():
                        # Extract URL from line
                        for word in line.split():
                            if word.startswith("https://") and "trycloudflare.com" in word:
                                return word.rstrip('.,;')

                except Exception as e:
                    logger.debug(f"Error reading tunnel output: {e}")
                    time.sleep(0.1)
            else:
                # No data available yet, keep waiting
                time.sleep(0.1)

        return None

    def stop_tunnel(self) -> bool:
        """
        Stop the tunnel process.

        Returns:
            True if stopped successfully, False otherwise
        """
        if self._tunnel_process is None:
            logger.info("No tunnel process to stop")
            return True

        try:
            logger.info("Stopping cloudflared tunnel...")
            self._tunnel_process.terminate()

            # Wait for process to terminate
            try:
                self._tunnel_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning("Tunnel process did not terminate gracefully, forcing kill")
                self._tunnel_process.kill()
                self._tunnel_process.wait()

            self._tunnel_process = None
            self._tunnel_url = None

            # Clear Redis key
            if self._redis_client:
                try:
                    self._redis_client.delete(self.redis_key)
                except Exception as e:
                    logger.debug(f"Failed to clear Redis key: {e}")

            logger.info("✅ Tunnel stopped successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to stop tunnel: {str(e)}", exc_info=True)
            return False

    def restart_tunnel(self) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Restart the tunnel.

        Returns:
            Tuple of (success, tunnel_url, error_message)
        """
        logger.info("Restarting tunnel...")
        self.stop_tunnel()
        return self.start_tunnel()

    def get_tunnel_url(self) -> Optional[str]:
        """
        Get current tunnel URL from Redis or local state.

        Returns:
            Tunnel URL or None if not available
        """
        # Try Redis first
        if self._redis_client:
            try:
                url = self._redis_client.get(self.redis_key)
                if url:
                    return url
            except Exception as e:
                logger.debug(f"Failed to get tunnel URL from Redis: {e}")

        # Fallback to local state
        return self._tunnel_url

    def get_status(self) -> Dict[str, Any]:
        """
        Get comprehensive tunnel status.

        Returns:
            Dict with tunnel status information
        """
        is_running = self.is_tunnel_running()
        tunnel_url = self.get_tunnel_url()

        status = {
            'enabled': self.enabled,
            'running': is_running,
            'url': tunnel_url,
            'port': self.port,
            'redis_enabled': self._redis_client is not None,
            'redis_key': self.redis_key if self._redis_client else None,
            'ttl_seconds': self.redis_ttl if self._redis_client else None
        }

        # Get Redis TTL if available
        if tunnel_url and self._redis_client:
            try:
                ttl = self._redis_client.ttl(self.redis_key)
                status['redis_ttl_remaining'] = ttl
            except Exception as e:
                logger.debug(f"Failed to get Redis TTL: {e}")

        return status

    @classmethod
    def from_env(cls) -> "CloudflaredTunnelService":
        """
        Create service instance from environment variables.

        Environment variables:
        - CLOUDFLARED_TUNNEL_ENABLED: Enable/disable tunnel (default: false)
        - CLOUDFLARED_TUNNEL_PORT: Local port to expose (default: 8000)
        - CLOUDFLARED_REDIS_URL: Optional Redis URL
        - CLOUDFLARED_REDIS_KEY: Redis key for tunnel URL (default: cloudflared:tunnel:url)
        - CLOUDFLARED_REDIS_TTL: Redis TTL in seconds (default: 3600)
        - CLOUDFLARED_TIMEOUT: Tunnel startup timeout in seconds (default: 30)

        Returns:
            CloudflaredTunnelService instance
        """
        return cls(
            port=int(os.getenv("CLOUDFLARED_TUNNEL_PORT", "8000")),
            enabled=os.getenv("CLOUDFLARED_TUNNEL_ENABLED", "false").lower() == "true",
            redis_url=os.getenv("CLOUDFLARED_REDIS_URL"),
            redis_key=os.getenv("CLOUDFLARED_REDIS_KEY", "cloudflared:tunnel:url"),
            redis_ttl=int(os.getenv("CLOUDFLARED_REDIS_TTL", "3600")),
            timeout=int(os.getenv("CLOUDFLARED_TIMEOUT", "30"))
        )
