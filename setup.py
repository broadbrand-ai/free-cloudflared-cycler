"""Setup configuration for free-cloudflared-cycler package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="free-cloudflared-cycler",
    version="0.1.0",
    author="Digitalise.com",
    author_email="dev@digitalise.com",
    description="Automatic management of free cloudflared tunnels with health monitoring",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/broadbrand-ai/free-cloudflared-cycler",
    project_urls={
        "Bug Tracker": "https://github.com/broadbrand-ai/free-cloudflared-cycler/issues",
        "Documentation": "https://github.com/broadbrand-ai/free-cloudflared-cycler#readme",
        "Source Code": "https://github.com/broadbrand-ai/free-cloudflared-cycler",
    },
    packages=find_packages(exclude=["tests", "examples"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Networking",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        # No hard dependencies for core functionality
    ],
    extras_require={
        "redis": ["redis>=4.0.0"],
        "celery": ["celery>=5.0.0"],
        "fastapi": ["fastapi>=0.100.0"],
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "all": [
            "redis>=4.0.0",
            "celery>=5.0.0",
            "fastapi>=0.100.0",
        ],
    },
    keywords=[
        "cloudflared",
        "tunnel",
        "cloudflare",
        "trycloudflare",
        "webhook",
        "development",
        "testing",
        "ngrok-alternative"
    ],
    license="MIT",
)
