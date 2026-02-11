# Installation Guide

## Prerequisites

### System Requirements
- Python 3.9 or higher
- pip (Python package manager)
- Root/Administrator privileges (for SYN scans)
- Node.js 16+ (for web UI)
- Docker (optional)

### Platform-Specific Requirements

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3 python3-pip libpcap-dev tcpdump

# Fedora/RHEL
sudo dnf install python3 python3-pip libpcap-devel tcpdump

# Arch
sudo pacman -S python python-pip libpcap tcpdump
```

#### macOS
```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install dependencies
brew install python libpcap

# Install Xcode Command Line Tools
xcode-select --install
```

#### Windows
1. Install Python from https://www.python.org/downloads/
2. Install Npcap from https://npcap.com/#download
3. Run Command Prompt or PowerShell as Administrator

## Installation Methods

### Method 1: Standard Installation

```bash
# Clone repository
git clone https://github.com/yourusername/netscanner.git
cd netscanner

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python netscanner.py --version
```

### Method 2: Docker Installation

```bash
# Build Docker image
docker build -t netscanner .

# Run scanner
docker run -it --network host --privileged netscanner -sS 192.168.1.1

# Or use docker-compose
docker-compose up scanner
```

### Method 3: Development Installation

```bash
# Clone repository
git clone https://github.com/yourusername/netscanner.git
cd netscanner

# Install in development mode
pip install -e .

# Install development dependencies
pip install pytest pytest-asyncio black pylint
```

## Web UI Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm start

# Or build for production
npm run build
```

## API Server Installation

```bash
# Install API dependencies (included in requirements.txt)
pip install flask flask-cors flask-restful

# Start API server
python api_server.py
```

## Post-Installation Setup

### 1. Verify Installation

```bash
# Check Python version
python --version

# Check if scapy is installed
python -c "import scapy; print('Scapy OK')"

# Test basic scan (requires root)
sudo python netscanner.py -sT -p 80 scanme.nmap.org
```

### 2. Configure Permissions (Linux/Mac)

For non-root scanning with capabilities:

```bash
# Set capabilities on Python binary
sudo setcap cap_net_raw,cap_net_admin=eip $(which python3)

# Or create a wrapper script
sudo cp netscanner.py /usr/local/bin/netscanner
sudo chmod +x /usr/local/bin/netscanner
```

### 3. Configure Firewall

Ensure your firewall allows outbound connections:

```bash
# Linux (iptables)
sudo iptables -A OUTPUT -p tcp --tcp-flags SYN,ACK,FIN,RST SYN -j ACCEPT

# macOS
# No special configuration needed

# Windows
# Allow Python through Windows Firewall
```

### 4. Create Configuration File

```bash
# Copy example config
cp config.yaml.example config.yaml

# Edit configuration
nano config.yaml
```

## Troubleshooting

### Common Issues

#### 1. "Permission denied" error
**Solution:** Run with sudo/administrator privileges
```bash
sudo python netscanner.py -sS 192.168.1.1
```

#### 2. "Scapy not found" error
**Solution:** Install scapy
```bash
pip install scapy
```

#### 3. "No module named 'pcap'" error (Windows)
**Solution:** Install Npcap from https://npcap.com/

#### 4. Slow scanning
**Solution:** Adjust timing template
```bash
python netscanner.py -T4 192.168.1.1
```

#### 5. "Cannot resolve hostname" error
**Solution:** Check DNS settings or use IP address directly

### Platform-Specific Issues

#### Linux
- If you get "Operation not permitted", ensure you have CAP_NET_RAW capability
- Check SELinux/AppArmor policies

#### macOS
- May need to disable System Integrity Protection for some features
- Ensure Xcode Command Line Tools are installed

#### Windows
- Must run as Administrator for SYN scans
- Ensure Npcap is installed with "WinPcap compatibility mode"
- Windows Defender may flag the scanner - add exception

## Verification

Run the test suite to verify installation:

```bash
# Run tests
pytest tests/

# Run specific test
pytest tests/test_scanner.py

# Run with coverage
pytest --cov=backend tests/
```

## Updating

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Update frontend
cd frontend
npm update
```

## Uninstallation

```bash
# Remove virtual environment
rm -rf venv/

# Remove installed files
pip uninstall -r requirements.txt

# Remove repository
cd ..
rm -rf netscanner/
```

## Next Steps

After installation:
1. Read the [Usage Guide](README.md#usage-examples)
2. Review [Configuration Options](config.yaml)
3. Explore [Script Development](scripts/README.md)
4. Check [API Documentation](docs/API.md)

## Support

If you encounter issues:
1. Check the [FAQ](docs/FAQ.md)
2. Search [GitHub Issues](https://github.com/yourusername/netscanner/issues)
3. Join our [Discord Community](https://discord.gg/netscanner)
4. Email: support@netscanner.io
