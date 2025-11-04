"""
Pytest configuration for free-cloudflared-cycler tests
"""

import pytest


def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers",
        "integration: marks tests as integration tests (require cloudflared installed)"
    )
