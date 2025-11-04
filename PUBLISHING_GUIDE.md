# Publishing Guide for free-cloudflared-cycler

## Package Complete! ✅

The free-cloudflared-cycler package has been successfully extracted and is ready to be published to the GitHub repository.

## What's Included

### Core Package
- **`cloudflared_cycler/service.py`** - Main tunnel management service
- **`cloudflared_cycler/celery_tasks.py`** - Celery integration for background tasks
- **`cloudflared_cycler/fastapi_router.py`** - FastAPI router for REST API endpoints
- **`cloudflared_cycler/__init__.py`** - Package initialization

### Examples
- **`examples/standalone_usage.py`** - Direct service usage examples
- **`examples/fastapi_integration.py`** - FastAPI integration example
- **`examples/celery_integration.py`** - Celery background tasks example

### Configuration
- **`setup.py`** - Python package setup (legacy)
- **`pyproject.toml`** - Modern Python packaging configuration
- **`MANIFEST.in`** - Package file inclusion rules

### Documentation
- **`README.md`** - Comprehensive documentation with usage examples
- **`CHANGELOG.md`** - Version history
- **`LICENSE`** - MIT License
- **`.gitignore`** - Git ignore rules

### Tests
- **`tests/test_service.py`** - Basic unit and integration tests
- **`tests/conftest.py`** - Pytest configuration

## Next Steps

### 1. Initialize Git Repository

```bash
cd free-cloudflared-cycler
git init
git add .
git commit -m "Initial commit: Free Cloudflared Tunnel Cycler v0.1.0"
```

### 2. Push to GitHub

Assuming you've created the repository at `https://github.com/broadbrand-ai/free-cloudflared-cycler`:

```bash
git remote add origin https://github.com/broadbrand-ai/free-cloudflared-cycler.git
git branch -M main
git push -u origin main
```

### 3. Create GitHub Release

1. Go to the repository on GitHub
2. Click "Releases" → "Create a new release"
3. Tag version: `v0.1.0`
4. Release title: `v0.1.0 - Initial Release`
5. Description: Copy from CHANGELOG.md
6. Publish release

### 4. (Optional) Publish to PyPI

If you want to make the package installable via `pip install free-cloudflared-cycler`:

```bash
# Install build tools
pip install build twine

# Build distribution packages
python -m build

# Upload to PyPI (requires PyPI account)
python -m twine upload dist/*
```

For test.pypi.org first:
```bash
python -m twine upload --repository testpypi dist/*
```

## Installation for Users

Once published, users can install the package:

### From GitHub
```bash
pip install git+https://github.com/broadbrand-ai/free-cloudflared-cycler.git
```

### From PyPI (if published)
```bash
pip install free-cloudflared-cycler

# With optional dependencies
pip install free-cloudflared-cycler[all]
```

## Usage in AFGRI Project

After publishing, you can replace the local implementation in the AFGRI project:

### 1. Install the package in AFGRI's API

```bash
cd /Users/vincentmaher/dev-projects/AFGRI/API
pip install git+https://github.com/broadbrand-ai/free-cloudflared-cycler.git
```

Add to `requirements.txt`:
```
free-cloudflared-cycler @ git+https://github.com/broadbrand-ai/free-cloudflared-cycler.git
```

### 2. Update the imports in AFGRI code

Replace:
```python
from app.services.cloudflare_tunnel_service import CloudflaredTunnelService
```

With:
```python
from cloudflared_cycler import CloudflaredTunnelService
```

Update files:
- `API/app/services/cloudflare_tunnel_service.py` → Delete (or keep as wrapper)
- `API/app/tasks/tunnel_management.py` → Update imports
- `API/app/routers/tunnel_admin.py` → Update imports

### 3. Environment variables remain the same

The package uses the same environment variables:
```bash
CLOUDFLARED_TUNNEL_ENABLED=true
CLOUDFLARED_TUNNEL_PORT=8000
CLOUDFLARED_REDIS_URL=redis://redis:6379/0
```

## Testing the Package

### Run unit tests
```bash
cd free-cloudflared-cycler
pytest tests/ -v
```

### Run integration tests (requires cloudflared installed)
```bash
pytest tests/ -v -m integration
```

### Test installation
```bash
# Create virtual environment
python -m venv test_env
source test_env/bin/activate

# Install package
pip install .

# Test import
python -c "from cloudflared_cycler import CloudflaredTunnelService; print('✅ Import successful')"
```

## Maintenance

### Updating the package

1. Make changes to the code
2. Update version in:
   - `cloudflared_cycler/__init__.py`
   - `setup.py`
   - `pyproject.toml`
3. Update CHANGELOG.md
4. Commit changes
5. Create new git tag
6. Push to GitHub
7. Create new release

### Version numbering

Follow [Semantic Versioning](https://semver.org/):
- **MAJOR** (1.0.0): Breaking changes
- **MINOR** (0.1.0): New features, backwards compatible
- **PATCH** (0.1.1): Bug fixes, backwards compatible

## Support

After publishing, users can:
- Report issues: https://github.com/broadbrand-ai/free-cloudflared-cycler/issues
- Ask questions: https://github.com/broadbrand-ai/free-cloudflared-cycler/discussions
- Contribute: Fork and submit pull requests

## Credits

Built by **Digitalise.com**, a proud member of **Digital Solutions Group** (https://dsg.co.za)

Licensed under MIT License - see LICENSE file for details.
