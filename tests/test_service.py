"""
Basic tests for CloudflaredTunnelService

Note: These tests require cloudflared to be installed.
Some tests are skipped if cloudflared is not available.
"""

import pytest
from unittest.mock import Mock, patch
from cloudflared_cycler import CloudflaredTunnelService


def test_service_initialization():
    """Test service initialization with custom parameters."""
    service = CloudflaredTunnelService(
        port=9000,
        enabled=True,
        redis_url=None,
        redis_key="test:tunnel",
        redis_ttl=1800,
        timeout=60
    )

    assert service.port == 9000
    assert service.enabled is True
    assert service.redis_key == "test:tunnel"
    assert service.redis_ttl == 1800
    assert service.timeout == 60


def test_service_from_env():
    """Test service creation from environment variables."""
    with patch.dict('os.environ', {
        'CLOUDFLARED_TUNNEL_ENABLED': 'true',
        'CLOUDFLARED_TUNNEL_PORT': '3000',
        'CLOUDFLARED_REDIS_TTL': '7200'
    }):
        service = CloudflaredTunnelService.from_env()

        assert service.enabled is True
        assert service.port == 3000
        assert service.redis_ttl == 7200


def test_service_disabled():
    """Test that disabled service doesn't start tunnels."""
    service = CloudflaredTunnelService(enabled=False)

    success, url, error = service.start_tunnel()

    assert success is False
    assert url is None
    assert error == "Tunnel management is disabled"


def test_is_tunnel_running_no_process():
    """Test is_tunnel_running when no process exists."""
    service = CloudflaredTunnelService(enabled=True)

    assert service.is_tunnel_running() is False


def test_stop_tunnel_no_process():
    """Test stopping tunnel when no process exists."""
    service = CloudflaredTunnelService(enabled=True)

    result = service.stop_tunnel()

    assert result is True  # Should succeed even with no process


def test_get_status():
    """Test get_status returns correct structure."""
    service = CloudflaredTunnelService(
        port=8000,
        enabled=True,
        redis_url=None
    )

    status = service.get_status()

    assert 'enabled' in status
    assert 'running' in status
    assert 'url' in status
    assert 'port' in status
    assert 'redis_enabled' in status

    assert status['enabled'] is True
    assert status['running'] is False
    assert status['port'] == 8000
    assert status['redis_enabled'] is False


def test_get_tunnel_url_no_tunnel():
    """Test get_tunnel_url when no tunnel is running."""
    service = CloudflaredTunnelService(enabled=True)

    url = service.get_tunnel_url()

    assert url is None


# Integration test - requires cloudflared to be installed
@pytest.mark.integration
def test_tunnel_lifecycle():
    """
    Integration test for complete tunnel lifecycle.

    This test requires cloudflared to be installed.
    Run with: pytest -m integration
    """
    import subprocess
    import time

    # Check if cloudflared is available
    try:
        subprocess.run(['cloudflared', '--version'], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("cloudflared not installed")

    service = CloudflaredTunnelService(
        port=8000,
        enabled=True,
        timeout=30
    )

    # Start tunnel
    success, url, error = service.start_tunnel()

    try:
        assert success is True, f"Failed to start tunnel: {error}"
        assert url is not None
        assert "trycloudflare.com" in url

        # Check status
        assert service.is_tunnel_running() is True
        assert service.get_tunnel_url() == url

        # Get status
        status = service.get_status()
        assert status['running'] is True
        assert status['url'] == url

    finally:
        # Always clean up
        service.stop_tunnel()
        time.sleep(1)

    # Verify tunnel is stopped
    assert service.is_tunnel_running() is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
