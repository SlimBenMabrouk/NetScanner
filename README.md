# NetScanner - Advanced Network Scanning Tool

⚠️ **LEGAL WARNING**: Scanning networks without explicit permission is illegal in most jurisdictions. This tool is for educational purposes and authorized security testing only. Always obtain written permission before scanning any network you don't own.

## 🎨 NEW: Full Graphical Interface!

**No command line needed!** NetScanner now includes a beautiful desktop GUI.

### Quick Start (Windows)
```cmd
run_gui.bat
```

### Quick Start (Linux/Mac)
```bash
python netscanner_gui.py
```

**Features:**
- 🖱️ Point-and-click interface
- 📊 Visual results display
- 🎨 Modern UI with tabs
- 📋 Real-time console output
- 💾 Save results easily
- ⚡ No browser needed!

See `GUI_GUIDE.md` for complete instructions.

---

## Features

- **Host Discovery**: ICMP, TCP SYN, UDP ping
- **Port Scanning**: TCP SYN, TCP Connect, UDP, Stealth scans
- **Service Detection**: Version detection and OS fingerprinting
- **Script Engine**: NSE-like plugin system with vulnerability checks
- **Evasion Techniques**: Packet fragmentation, decoys, timing templates
- **Multiple Output Formats**: JSON, XML, HTML, plain text
- **Real-time Progress**: Live scan status and results
- **Web Dashboard**: React-based GUI for scan management
- **API Server**: RESTful API for remote scanning
- **Docker Support**: Containerized deployment

## Architecture

```
netscanner/
├── backend/           # Python async scanning engine
├── frontend/          # React web dashboard
├── scripts/           # NSE-like scanning scripts
├── docker/            # Docker configuration
└── docs/              # Documentation
```

## Installation

### Prerequisites
- Python 3.9+
- Node.js 16+ (for web UI)
- Docker (optional)

### Quick Start

```bash
# Clone repository
git clone https://github.com/yourusername/netscanner.git
cd netscanner

# Install Python dependencies
pip install -r requirements.txt

# Run CLI scanner
python netscanner.py -h

# Start web UI (optional)
cd frontend
npm install
npm start
```

### Docker Installation

```bash
docker build -t netscanner .
docker run -it --network host netscanner -sS -p 1-1000 192.168.1.1
```

## Quick Start - Graphical Interface

### Desktop GUI (Easiest - No Command Line!)

**Windows:**
```cmd
run_gui.bat
```

**Linux/Mac:**
```bash
python netscanner_gui.py
```

This opens a **full graphical desktop application** with:
- 🖱️ Point-and-click interface
- 📊 Visual results display
- 🎨 Modern UI with tabs and buttons
- 📋 Real-time console output
- 💾 Save results to file

**No browser needed!** Pure desktop application.

---

## Usage Examples

### Basic Scans (Command Line)

```bash
# Scan single host
python netscanner.py 192.168.1.1

# Scan CIDR range
python netscanner.py 192.168.1.0/24

# Scan specific ports
python netscanner.py -p 22,80,443 example.com

# Scan port range
python netscanner.py -p 1-1000 192.168.1.1
```

### Scan Types

```bash
# TCP SYN scan (stealth)
python netscanner.py -sS 192.168.1.1

# TCP Connect scan
python netscanner.py -sT 192.168.1.1

# UDP scan
python netscanner.py -sU -p 53,161 192.168.1.1

# Ping scan (host discovery only)
python netscanner.py -sn 192.168.1.0/24
```

### Advanced Features

```bash
# Aggressive scan (OS detection, version detection, scripts)
python netscanner.py -A 192.168.1.1

# Service version detection
python netscanner.py -sV 192.168.1.1

# OS detection
python netscanner.py -O 192.168.1.1

# Script scanning
python netscanner.py --script vuln,exploit 192.168.1.1

# Top 100 ports
python netscanner.py --top-ports 100 192.168.1.1
```

### Timing and Performance

```bash
# Timing templates (T0=paranoid, T5=insane)
python netscanner.py -T4 192.168.1.0/24

# Custom rate limiting
python netscanner.py --min-rate 100 --max-rate 1000 192.168.1.1

# Skip host discovery
python netscanner.py -Pn 192.168.1.1
```

### Evasion Techniques

```bash
# Fragment packets
python netscanner.py -f 192.168.1.1

# Use decoy IPs
python netscanner.py -D 192.168.1.5,192.168.1.6,ME 192.168.1.1

# Spoof MAC address
python netscanner.py --spoof-mac 00:11:22:33:44:55 192.168.1.1

# Random data length
python netscanner.py --data-length 25 192.168.1.1
```

### Output Formats

```bash
# Save all formats
python netscanner.py -oA scan_results 192.168.1.1

# JSON output
python netscanner.py -oJ results.json 192.168.1.1

# XML output
python netscanner.py -oX results.xml 192.168.1.1

# HTML report
python netscanner.py -oH results.html 192.168.1.1
```

## How It Works

### 1. Host Discovery
- Sends ICMP echo requests, TCP SYN to common ports, UDP probes
- Analyzes responses to determine if host is alive
- Supports ARP scanning for local networks

### 2. Port Scanning
- **TCP SYN**: Sends SYN packet, analyzes SYN-ACK response (stealth)
- **TCP Connect**: Completes full TCP handshake
- **UDP**: Sends UDP packets, detects open ports via ICMP unreachable
- Uses raw sockets for packet crafting (requires root/admin)

### 3. Service Detection
- Sends protocol-specific probes to open ports
- Matches responses against signature database
- Extracts version information from banners

### 4. OS Detection
- Analyzes TCP/IP stack fingerprints
- Examines TTL, window size, TCP options
- Compares against known OS signatures

### 5. Script Engine
- Modular plugin system for custom checks
- Pre-built scripts for common vulnerabilities
- Supports Lua-like scripting interface

### 6. Evasion
- Packet fragmentation to bypass firewalls
- Decoy IPs to mask real source
- Timing adjustments to avoid IDS detection

## API Usage

Start the API server:

```bash
python api_server.py
```

Example API calls:

```bash
# Start scan
curl -X POST http://localhost:5000/api/scan \
  -H "Content-Type: application/json" \
  -d '{"target": "192.168.1.1", "ports": "1-1000", "scan_type": "syn"}'

# Get scan status
curl http://localhost:5000/api/scan/scan_id_123

# List all scans
curl http://localhost:5000/api/scans
```

## Web Dashboard

Access at `http://localhost:3000` after starting the frontend:

- Create and manage scans
- Real-time progress monitoring
- Interactive network visualization
- Export and share results

## Configuration

Edit `config.yaml`:

```yaml
scanner:
  default_timeout: 2
  max_concurrent: 100
  default_timing: T3
  
output:
  default_format: json
  save_directory: ./results
  
api:
  host: 0.0.0.0
  port: 5000
  auth_required: true
```

## Development

```bash
# Run tests
pytest tests/

# Lint code
pylint backend/

# Format code
black backend/
```

## 📚 Documentation

### User Guides
- **[GUI_GUIDE.md](GUI_GUIDE.md)** - Complete graphical interface guide
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Quick reference for common tasks
- **[QUICKSTART.md](QUICKSTART.md)** - Quick start guide
- **[EXAMPLES.md](EXAMPLES.md)** - Comprehensive usage examples

### Performance & Optimization
- **[SPEED_OPTIMIZATION_GUIDE.md](SPEED_OPTIMIZATION_GUIDE.md)** - How to make scanning faster ⚡
- **[SCANNING_STRATEGY_EXPLAINED.md](SCANNING_STRATEGY_EXPLAINED.md)** - How scanning works (with diagrams)
- **[SPEED_CHEAT_SHEET.txt](SPEED_CHEAT_SHEET.txt)** - Quick speed tips

### Technical Documentation
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[INSTALL.md](INSTALL.md)** - Detailed installation instructions
- **[FEATURES.md](FEATURES.md)** - Complete feature list
- **[FIXES_APPLIED.md](FIXES_APPLIED.md)** - Recent fixes and improvements

### Project Information
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Project overview
- **[DELIVERY_SUMMARY.md](DELIVERY_SUMMARY.md)** - Complete deliverables
- **[CHANGELOG.md](CHANGELOG.md)** - Version history
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribution guidelines

## License

MIT License - See LICENSE file

## Contributing

Pull requests welcome! Please read CONTRIBUTING.md first.

## Disclaimer

This tool is provided for educational and authorized security testing purposes only. The authors are not responsible for misuse or damage caused by this program. Always ensure you have explicit permission before scanning any network.
