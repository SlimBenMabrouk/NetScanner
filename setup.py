#!/usr/bin/env python3
"""
NetScanner Setup Script
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text() if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    requirements = [
        line.strip() 
        for line in requirements_file.read_text().splitlines() 
        if line.strip() and not line.startswith('#')
    ]

setup(
    name="netscanner",
    version="1.0.0",
    description="Advanced Network Scanning Tool",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="NetScanner Team",
    author_email="support@netscanner.io",
    url="https://github.com/yourusername/netscanner",
    packages=find_packages(),
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'netscanner=netscanner:main',
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Information Technology",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Security",
        "Topic :: System :: Networking",
    ],
    python_requires=">=3.9",
    keywords="network scanner security nmap port-scanner vulnerability-scanner",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/netscanner/issues",
        "Source": "https://github.com/yourusername/netscanner",
        "Documentation": "https://github.com/yourusername/netscanner/blob/main/README.md",
    },
)
