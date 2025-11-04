# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-11-04

### Added
- Initial release of free-cloudflared-cycler
- Core `CloudflaredTunnelService` for tunnel lifecycle management
- Automatic URL extraction from cloudflared output
- Health monitoring and auto-restart functionality
- Optional Redis integration for distributed tunnel URL storage
- Celery tasks for background health checks
- FastAPI router for REST API endpoints
- Environment variable configuration support
- Comprehensive documentation and examples
- Support for Python 3.8+

### Features
- Start/stop/restart free cloudflared tunnels programmatically
- Parse and extract tunnel URLs automatically
- Check tunnel health and status
- Store tunnel URLs in Redis with TTL
- Celery Beat integration for periodic health checks
- Ready-to-use FastAPI router
- Multiple integration examples (standalone, FastAPI, Celery)

[0.1.0]: https://github.com/broadbrand-ai/free-cloudflared-cycler/releases/tag/v0.1.0
