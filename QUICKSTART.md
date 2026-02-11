# NetScanner Quick Start Guide

Get up and running with NetScanner in 5 minutes!

## ⚠️ Legal Warning

**STOP!** Before you proceed:
- Scanning networks without permission is **ILLEGAL**
- Only scan systems you own or have written authorization to test
- Violating this can result in criminal prosecution

By using this tool, you accept full responsibility for your actions.

## Installation (2 minutes)

### Option 1: Quick Install (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/netscanner.git
cd netscanner

# Install dependencies
pip install -r requirements.txt

# Verify installation
python netscanner.py --version
```

### Option 2: Docker (Easiest)

```bash
# Build image
docker build -t netscanner .

# Run scanner
docker run -it --network host --privileged netscanner --help
```

## Your First Scan (1 minute)

### 1. Basic Scan (No root required)

```bash
# Scan a single host with TCP Connect
python netscanner.py -sT -p 80,443 scanme.nmap.org
```

Expected output:
```
╔═══════════════════════════════════════════════════════════╗
║              NetScanner v1.0.0                            ║
║         Advanced Network Scanning Tool                    ║
╚═══════════════════════════════════════════════════════════╝

⚠️  WARNING: Unauthorized scanning is illegal!
   Only scan networks you own or have permission to test.

📡 Scanning 1 target(s)...

🔍 Starting scan at 2024-01-15 10:30:00
⚙️  Scan type: CONNECT
⏱️  Timing: NORMAL

🎯 Scanning scanme.nmap.org...
  Scanning 2 port(s)...
  ✅ Found 2 open port(s)

PORT     STATE    SERVICE
80/tcp   open     http
443/tcp  open     https

✅ Scan complete! Scanned 1 host(s)
```

### 2. Stealth Scan (Requires root/admin)

```bash
# TCP SYN scan (stealth)
sudo python netscanner.py -sS -p 1-1000 192.168.1.1
```

### 3. Network Discovery

```bash
# Find all hosts on your local network
python netscanner.py -sn 192.168.1.0/24
```

## Common Use Cases (2 minutes)

### Web Server Scan
```bash
python netscanner.py -sV -p 80,443,8080 example.com
```

### Comprehensive Scan
```bash
sudo python netscanner.py -A -T4 192.168.1.1
```
This enables:
- OS detection (-O)
- Version detection (-sV)
- Script scanning (--script)
- Aggressive timing (-T4)

### Vulnerability Check
```bash
python netscanner.py --script vuln 192.168.1.1
```

### Save Results
```bash
python netscanner.py -oA my_scan 192.168.1.1
```
Creates:
- my_scan.txt (plain text)
- my_scan.json (JSON)
- my_scan.xml (XML)
- my_scan.html (HTML report)

## Web Dashboard (Optional)

### Start API Server
```bash
python api_server.py
```
Access at: http://localhost:5000

### Start Web UI
```bash
cd frontend
npm install
npm start
```
Access at: http://localhost:3000

## Understanding Output

### Port States
- **open**: Port is accepting connections
- **closed**: Port is accessible but no service listening
- **filtered**: Firewall is blocking access
- **open|filtered**: Cannot determine (common with UDP)

### Timing Templates
- **T0-T1**: Slow, stealthy (IDS evasion)
- **T2**: Polite (production networks)
- **T3**: Normal (default)
- **T4-T5**: Fast (test networks only)

## Common Options Cheat Sheet

```bash
# Target specification
192.168.1.1              # Single IP
example.com              # Domain
192.168.1.0/24          # CIDR range
192.168.1.1-50          # IP range

# Port specification
-p 80                    # Single port
-p 80,443               # Multiple ports
-p 1-1000               # Port range
-p-                     # All ports (1-65535)
--top-ports 100         # Top 100 ports
-F                      # Fast (top 100)

# Scan types
-sS                     # TCP SYN (stealth, needs root)
-sT                     # TCP Connect (no root needed)
-sU                     # UDP scan
-sn                     # Ping scan only

# Detection
-sV                     # Service version
-O                      # OS detection
-A                      # Aggressive (all detection)

# Timing
-T0 to -T5              # Timing templates
--min-rate 100          # Min packets/sec
--max-rate 1000         # Max packets/sec

# Output
-oN file.txt            # Normal output
-oX file.xml            # XML output
-oJ file.json           # JSON output
-oA basename            # All formats

# Scripts
--script default        # Default scripts
--script vuln           # Vulnerability checks
--script http-*         # All HTTP scripts

# Evasion
-f                      # Fragment packets
-D RND:10               # Use 10 decoy IPs
--spoof-mac 0           # Random MAC
```

## Troubleshooting

### "Permission denied"
**Solution**: Use `sudo` for SYN scans
```bash
sudo python netscanner.py -sS 192.168.1.1
```

### "Scapy not found"
**Solution**: Install scapy
```bash
pip install scapy
```

### Scan is too slow
**Solution**: Use faster timing
```bash
python netscanner.py -T4 192.168.1.1
```

### Windows: "No module named 'pcap'"
**Solution**: Install Npcap from https://npcap.com/

## Next Steps

1. **Read the full documentation**: `README.md`
2. **See more examples**: `EXAMPLES.md`
3. **Learn the architecture**: `ARCHITECTURE.md`
4. **Install guide**: `INSTALL.md`
5. **Write custom scripts**: `scripts/README.md`

## Example Workflow

```bash
# 1. Discover hosts
python netscanner.py -sn 192.168.1.0/24 -oN discovery.txt

# 2. Scan discovered hosts
python netscanner.py -sS -p 1-1000 -iL discovery.txt -oA port_scan

# 3. Detailed scan of interesting hosts
python netscanner.py -A -p- 192.168.1.10 -oA detailed_scan

# 4. Vulnerability check
python netscanner.py --script vuln 192.168.1.10 -oA vuln_scan
```

## Best Practices

1. **Always get permission** before scanning
2. **Start with less aggressive scans** (-sT, -T2)
3. **Save your results** (-oA)
4. **Use appropriate timing** for the network
5. **Test on your own systems** first

## Getting Help

```bash
# Show help
python netscanner.py -h

# Show version
python netscanner.py --version

# Verbose output
python netscanner.py -v 192.168.1.1

# Very verbose
python netscanner.py -vv 192.168.1.1
```

## Safe Testing Targets

These hosts allow scanning for testing:
- `scanme.nmap.org` (Nmap's official test server)
- Your own local machines
- Virtual machines you control
- Lab environments

**Never scan**:
- Production systems without permission
- Government networks
- Financial institutions
- Healthcare systems
- Any system you don't own

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────┐
│                 NetScanner Quick Reference               │
├─────────────────────────────────────────────────────────┤
│ Basic Scan:                                             │
│   python netscanner.py 192.168.1.1                      │
│                                                         │
│ Stealth Scan:                                           │
│   sudo python netscanner.py -sS 192.168.1.1             │
│                                                         │
│ Service Detection:                                      │
│   python netscanner.py -sV 192.168.1.1                  │
│                                                         │
│ OS Detection:                                           │
│   sudo python netscanner.py -O 192.168.1.1              │
│                                                         │
│ Aggressive Scan:                                        │
│   sudo python netscanner.py -A -T4 192.168.1.1          │
│                                                         │
│ Vulnerability Scan:                                     │
│   python netscanner.py --script vuln 192.168.1.1        │
│                                                         │
│ Save Results:                                           │
│   python netscanner.py -oA results 192.168.1.1          │
└─────────────────────────────────────────────────────────┘
```

## You're Ready!

You now know enough to start using NetScanner. Remember:
- ✅ Get permission first
- ✅ Start with safe scans
- ✅ Save your results
- ✅ Read the full docs for advanced features

Happy (legal) scanning! 🔍
