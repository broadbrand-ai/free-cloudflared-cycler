"""
Free Cloudflared Tunnel Cycler

A Python package for automatically managing free cloudflared tunnels.
Provides automatic tunnel lifecycle management, health monitoring, and URL extraction.
"""

from .service import CloudflaredTunnelService

__version__ = "0.1.0"
__all__ = ["CloudflaredTunnelService"]
