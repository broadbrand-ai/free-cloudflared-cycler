# Free Cloudflared Tunnel Cycler

Automatic management of free [cloudflared](https://github.com/cloudflare/cloudflared) tunnels (`trycloudflare.com`) with health monitoring, auto-restart, and Redis integration.

Perfect for development, testing, and webhook delivery without manual tunnel management.

## Features

- ✅ **Automatic Tunnel Management** - Start, stop, and restart free cloudflared tunnels programmatically
- ✅ **URL Extraction** - Automatically parse and extract tunnel URLs from cloudflared output
- ✅ **Health Monitoring** - Check tunnel health and status
- ✅ **Auto-Restart** - Automatically restart tunnels when they die
- ✅ **Redis Integration** - Optional distributed tunnel URL storage for multi-process access
- ✅ **Celery Tasks** - Background tunnel health checks with Celery Beat
- ✅ **FastAPI Router** - Ready-to-use REST API endpoints for tunnel control
- ✅ **Environment Config** - Configure via environment variables
- ✅ **No Authentication Required** - Uses free cloudflared tunnels (no Cloudflare account needed)

## Why Use This?

Free cloudflared tunnels are perfect for:
- **Development & Testing** - Expose your local server to the internet without port forwarding
- **Webhook Testing** - Receive webhooks from external services (PayFast, Stripe, PayPal, etc.)
- **Quick Demos** - Show your work to clients without deployment
- **CI/CD Testing** - Test integrations in your CI pipeline
- **No ngrok Required** - Free alternative to ngrok without time limits or account requirements

## Installation

### Basic Installation

```bash
# Install via pip (once published to PyPI)
pip install free-cloudflared-cycler

# Or install from GitHub
pip install git+https://github.com/broadbrand-ai/free-cloudflared-cycler.git
```

### With Optional Dependencies

```bash
# Install with Redis support
pip install free-cloudflared-cycler[redis]

# Install with Celery support
pip install free-cloudflared-cycler[celery]

# Install with FastAPI support
pip install free-cloudflared-cycler[fastapi]

# Install all optional dependencies
pip install free-cloudflared-cycler[all]
```

### Install cloudflared CLI

The package requires the `cloudflared` CLI tool:

```bash
# macOS
brew install cloudflared

# Linux
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64
sudo mv cloudflared-linux-amd64 /usr/local/bin/cloudflared
sudo chmod +x /usr/local/bin/cloudflared

# Windows
# Download from: https://github.com/cloudflare/cloudflared/releases
```

## Quick Start

### Basic Usage

```python
from cloudflared_cycler import CloudflaredTunnelService

# Create service instance
service = CloudflaredTunnelService(
    port=8000,        # Your local server port
    enabled=True      # Enable tunnel management
)

# Start tunnel
success, url, error = service.start_tunnel()

if success:
    print(f"✅ Tunnel running at: {url}")
    # Your local server at http://localhost:8000
    # is now accessible via the tunnel URL
else:
    print(f"❌ Failed to start tunnel: {error}")

# Get status
status = service.get_status()
print(f"Running: {status['running']}")
print(f"URL: {status['url']}")

# Stop tunnel
service.stop_tunnel()
```

### Using Environment Variables

```python
from cloudflared_cycler import CloudflaredTunnelService

# Configure via environment variables:
# export CLOUDFLARED_TUNNEL_ENABLED=true
# export CLOUDFLARED_TUNNEL_PORT=8000
# export CLOUDFLARED_REDIS_URL=redis://localhost:6379/0

service = CloudflaredTunnelService.from_env()
service.start_tunnel()
```

## Integration Guides

### FastAPI Integration

```python
from fastapi import FastAPI
from cloudflared_cycler import CloudflaredTunnelService
from cloudflared_cycler.fastapi_router import create_tunnel_router

app = FastAPI()

# Initialize tunnel service
tunnel_service = CloudflaredTunnelService.from_env()

# Add tunnel management endpoints
tunnel_router = create_tunnel_router(tunnel_service)
app.include_router(tunnel_router)

@app.on_event("startup")
async def startup():
    """Start tunnel on app startup."""
    tunnel_service.start_tunnel()

@app.on_event("shutdown")
async def shutdown():
    """Stop tunnel on app shutdown."""
    tunnel_service.stop_tunnel()
```

This adds the following endpoints to your API:
- `GET /admin/tunnel/status` - Get tunnel status
- `POST /admin/tunnel/start` - Start tunnel
- `POST /admin/tunnel/stop` - Stop tunnel
- `POST /admin/tunnel/restart` - Restart tunnel
- `GET /admin/tunnel/url` - Get tunnel URL
- `GET /admin/tunnel/health` - Health check

### Celery Integration

```python
from celery import Celery
from cloudflared_cycler.celery_tasks import register_celery_beat_schedule

app = Celery('myapp', broker='redis://localhost:6379/0')

# Register automatic tunnel health checks every 5 minutes
register_celery_beat_schedule(app, schedule_interval_seconds=300)
```

Available Celery tasks:
- `cloudflared.check_tunnel_health` - Health check with auto-restart
- `cloudflared.ensure_tunnel_running` - Ensure tunnel is running
- `cloudflared.restart_tunnel` - Manually restart tunnel
- `cloudflared.get_tunnel_status` - Get tunnel status

Run Celery worker and beat:
```bash
# Start worker
celery -A myapp worker --loglevel=info

# Start beat scheduler (runs periodic health checks)
celery -A myapp beat --loglevel=info
```

### Redis Integration

Store tunnel URLs in Redis for multi-process access:

```python
service = CloudflaredTunnelService(
    port=8000,
    redis_url="redis://localhost:6379/0",
    redis_key="myapp:tunnel:url",
    redis_ttl=3600  # 1 hour
)

# Start tunnel - URL is automatically stored in Redis
service.start_tunnel()

# Other processes can retrieve the URL
url = service.get_tunnel_url()  # Fetches from Redis
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CLOUDFLARED_TUNNEL_ENABLED` | `false` | Enable/disable tunnel management |
| `CLOUDFLARED_TUNNEL_PORT` | `8000` | Local port to expose |
| `CLOUDFLARED_REDIS_URL` | `None` | Optional Redis URL for distributed access |
| `CLOUDFLARED_REDIS_KEY` | `cloudflared:tunnel:url` | Redis key for storing tunnel URL |
| `CLOUDFLARED_REDIS_TTL` | `3600` | Redis TTL in seconds |
| `CLOUDFLARED_TIMEOUT` | `30` | Tunnel startup timeout in seconds |

### Programmatic Configuration

```python
service = CloudflaredTunnelService(
    port=8000,                    # Local port to expose
    enabled=True,                 # Enable tunnel management
    redis_url="redis://...",      # Optional Redis URL
    redis_key="tunnel:url",       # Redis key
    redis_ttl=3600,               # Redis TTL (seconds)
    timeout=30                    # Startup timeout (seconds)
)
```

## API Reference

### CloudflaredTunnelService

#### Methods

**`start_tunnel() -> Tuple[bool, Optional[str], Optional[str]]`**
- Starts a new tunnel
- Returns: `(success, tunnel_url, error_message)`

**`stop_tunnel() -> bool`**
- Stops the running tunnel
- Returns: `True` if successful

**`restart_tunnel() -> Tuple[bool, Optional[str], Optional[str]]`**
- Restarts the tunnel
- Returns: `(success, tunnel_url, error_message)`

**`is_tunnel_running() -> bool`**
- Checks if tunnel process is running
- Returns: `True` if running

**`get_tunnel_url() -> Optional[str]`**
- Gets current tunnel URL
- Returns: URL string or `None`

**`get_status() -> Dict[str, Any]`**
- Gets comprehensive tunnel status
- Returns: Status dictionary

**`from_env() -> CloudflaredTunnelService`** (classmethod)
- Creates service from environment variables
- Returns: Service instance

## Use Cases

### 1. PayFast Webhook Testing

```python
from fastapi import FastAPI
from cloudflared_cycler import CloudflaredTunnelService

app = FastAPI()
service = CloudflaredTunnelService(port=8000)

@app.on_event("startup")
async def startup():
    success, url, _ = service.start_tunnel()
    if success:
        print(f"Configure PayFast return_url: {url}/payfast/return")
        print(f"Configure PayFast notify_url: {url}/payfast/notify")

@app.post("/payfast/notify")
async def payfast_webhook(request: Request):
    # Handle PayFast IPN webhook
    pass
```

### 2. Continuous Integration Testing

```yaml
# .github/workflows/test.yml
name: Integration Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      - name: Install cloudflared
        run: |
          wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64
          sudo mv cloudflared-linux-amd64 /usr/local/bin/cloudflared
          sudo chmod +x /usr/local/bin/cloudflared

      - name: Run tests with tunnel
        run: |
          # Your test suite can now access tunnel URLs
          pytest tests/
```

### 3. Development Environment

```python
# manage.py or similar
import os
from cloudflared_cycler import CloudflaredTunnelService

if os.getenv('ENVIRONMENT') == 'development':
    service = CloudflaredTunnelService.from_env()
    success, url, _ = service.start_tunnel()

    if success:
        print(f"🚀 Development server running")
        print(f"   Local:  http://localhost:8000")
        print(f"   Public: {url}")
```

## Troubleshooting

### Tunnel not starting

```bash
# Check if cloudflared is installed
which cloudflared

# Try starting manually
cloudflared tunnel --url http://localhost:8000

# Check logs
export CLOUDFLARED_TUNNEL_ENABLED=true
python -c "
from cloudflared_cycler import CloudflaredTunnelService
import logging
logging.basicConfig(level=logging.DEBUG)
service = CloudflaredTunnelService.from_env()
service.start_tunnel()
"
```

### URL extraction fails

The package looks for URLs matching `https://*.trycloudflare.com` in cloudflared output. If extraction fails:
1. Ensure cloudflared is up to date
2. Check that the tunnel actually starts (run manually)
3. Increase timeout: `CloudflaredTunnelService(timeout=60)`

### Redis connection issues

```python
# Test Redis connection
import redis
client = redis.from_url('redis://localhost:6379/0')
client.ping()  # Should return True
```

## Comparison with Alternatives

| Feature | free-cloudflared-cycler | ngrok | localtunnel |
|---------|------------------------|-------|-------------|
| Free tier | Unlimited | 1 hour sessions | Unlimited |
| Account required | No | Yes | No |
| Custom domains | No | Paid only | No |
| Auto-restart | ✅ Yes | No | No |
| Python API | ✅ Yes | CLI only | CLI only |
| Health monitoring | ✅ Yes | No | No |
| Celery integration | ✅ Yes | No | No |
| FastAPI router | ✅ Yes | No | No |

## Examples

See the [`examples/`](./examples/) directory for complete working examples:

- [`standalone_usage.py`](./examples/standalone_usage.py) - Direct service usage
- [`fastapi_integration.py`](./examples/fastapi_integration.py) - FastAPI integration
- [`celery_integration.py`](./examples/celery_integration.py) - Celery background tasks

## Development

```bash
# Clone repository
git clone https://github.com/broadbrand-ai/free-cloudflared-cycler.git
cd free-cloudflared-cycler

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black cloudflared_cycler/

# Type checking
mypy cloudflared_cycler/
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Cloudflare](https://www.cloudflare.com/) for providing free cloudflared tunnels
- Built by [Digitalise.com](https://digitalise.com), a proud member of [Digital Solutions Group](https://dsg.co.za)

## Support

- 📝 [Documentation](https://github.com/broadbrand-ai/free-cloudflared-cycler#readme)
- 🐛 [Issue Tracker](https://github.com/broadbrand-ai/free-cloudflared-cycler/issues)
- 💬 [Discussions](https://github.com/broadbrand-ai/free-cloudflared-cycler/discussions)

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history.

---

**Made with ❤️ by [Digitalise.com](https://digitalise.com)**

*Digitalise is a proud member of [Digital Solutions Group](https://dsg.co.za)*
