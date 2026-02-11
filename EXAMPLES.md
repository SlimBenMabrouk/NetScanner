# NetScanner Usage Examples

## Basic Scanning

### Single Host Scan
```bash
# Scan single IP
python netscanner.py 192.168.1.1

# Scan domain
python netscanner.py example.com

# Scan with specific ports
python netscanner.py -p 22,80,443 192.168.1.1
```

### Network Range Scanning
```bash
# CIDR notation
python netscanner.py 192.168.1.0/24

# IP range
python netscanner.py 192.168.1.1-50

# Multiple targets
python netscanner.py 192.168.1.1 192.168.1.5 example.com
```

## Port Specification

### Port Ranges
```bash
# Scan ports 1-100
python netscanner.py -p 1-100 192.168.1.1

# Scan all ports
python netscanner.py -p 1-65535 192.168.1.1

# Multiple ranges
python netscanner.py -p 1-100,443,8000-9000 192.168.1.1
```

### Common Port Sets
```bash
# Top 100 ports
python netscanner.py --top-ports 100 192.168.1.1

# Fast scan (top 100)
python netscanner.py -F 192.168.1.1

# Top 1000 ports
python netscanner.py --top-ports 1000 192.168.1.0/24
```

## Scan Types

### TCP Scans
```bash
# TCP SYN scan (stealth, requires root)
sudo python netscanner.py -sS 192.168.1.1

# TCP Connect scan (no root required)
python netscanner.py -sT 192.168.1.1

# Scan specific service ports
python netscanner.py -sT -p 80,443,8080 192.168.1.1
```

### UDP Scans
```bash
# UDP scan (slow, requires root)
sudo python netscanner.py -sU -p 53,161,123 192.168.1.1

# Combined TCP and UDP
sudo python netscanner.py -sS -sU -p 1-1000 192.168.1.1
```

### Host Discovery
```bash
# Ping scan only (no port scan)
python netscanner.py -sn 192.168.1.0/24

# Skip ping, assume host is up
python netscanner.py -Pn -p 80,443 192.168.1.1

# List scan (just list targets, no scan)
python netscanner.py -sL 192.168.1.0/24
```

## Service and OS Detection

### Service Version Detection
```bash
# Detect service versions
python netscanner.py -sV 192.168.1.1

# Intense version detection
python netscanner.py -sV --version-intensity 9 192.168.1.1

# Light version detection
python netscanner.py -sV --version-intensity 2 192.168.1.1
```

### OS Detection
```bash
# OS detection
sudo python netscanner.py -O 192.168.1.1

# Aggressive OS detection
sudo python netscanner.py -O --osscan-guess 192.168.1.1

# OS detection with version detection
sudo python netscanner.py -O -sV 192.168.1.1
```

### Aggressive Scan
```bash
# Enable OS detection, version detection, script scanning, and traceroute
sudo python netscanner.py -A 192.168.1.1

# Aggressive scan with timing
sudo python netscanner.py -A -T4 192.168.1.0/24
```

## Script Scanning

### Default Scripts
```bash
# Run default scripts
python netscanner.py --script default 192.168.1.1

# Run specific script
python netscanner.py --script http-headers 192.168.1.1

# Run multiple scripts
python netscanner.py --script "http-*,ssh-*" 192.168.1.1
```

### Vulnerability Scanning
```bash
# Run vulnerability scripts
python netscanner.py --script vuln 192.168.1.1

# Specific vulnerability check
python netscanner.py --script http-vuln-cve 192.168.1.1

# All vulnerability and exploit scripts
python netscanner.py --script "vuln,exploit" 192.168.1.1
```

### Script Arguments
```bash
# Pass arguments to scripts
python netscanner.py --script http-headers --script-args "path=/admin" 192.168.1.1
```

## Timing and Performance

### Timing Templates
```bash
# Paranoid (slowest, IDS evasion)
python netscanner.py -T0 192.168.1.1

# Sneaky
python netscanner.py -T1 192.168.1.1

# Polite (slower, less bandwidth)
python netscanner.py -T2 192.168.1.1

# Normal (default)
python netscanner.py -T3 192.168.1.1

# Aggressive (fast, assumes good network)
python netscanner.py -T4 192.168.1.0/24

# Insane (very fast, may miss results)
python netscanner.py -T5 192.168.1.0/24
```

### Custom Timing
```bash
# Set minimum packet rate
python netscanner.py --min-rate 100 192.168.1.0/24

# Set maximum packet rate
python netscanner.py --max-rate 1000 192.168.1.0/24

# Set both min and max rate
python netscanner.py --min-rate 50 --max-rate 500 192.168.1.0/24

# Set host timeout
python netscanner.py --host-timeout 30 192.168.1.1
```

### Parallelization
```bash
# Scan multiple hosts in parallel
python netscanner.py --max-parallelism 100 192.168.1.0/24

# Limit concurrent probes
python netscanner.py --max-rate 100 192.168.1.0/24
```

## Firewall/IDS Evasion

### Packet Fragmentation
```bash
# Fragment packets
sudo python netscanner.py -f 192.168.1.1

# Use 8-byte fragments
sudo python netscanner.py -f --mtu 8 192.168.1.1
```

### Decoy Scanning
```bash
# Use decoy IPs
sudo python netscanner.py -D 192.168.1.5,192.168.1.6,ME 192.168.1.1

# Random decoys
sudo python netscanner.py -D RND:10 192.168.1.1
```

### MAC Address Spoofing
```bash
# Spoof MAC address
sudo python netscanner.py --spoof-mac 00:11:22:33:44:55 192.168.1.1

# Random MAC
sudo python netscanner.py --spoof-mac 0 192.168.1.1

# Vendor-specific MAC
sudo python netscanner.py --spoof-mac Dell 192.168.1.1
```

### Other Evasion Techniques
```bash
# Append random data to packets
sudo python netscanner.py --data-length 25 192.168.1.1

# Randomize target scan order
python netscanner.py --randomize-hosts 192.168.1.0/24

# Use bad checksums
sudo python netscanner.py --badsum 192.168.1.1
```

## Output Options

### Output Formats
```bash
# Normal output to file
python netscanner.py -oN scan.txt 192.168.1.1

# XML output
python netscanner.py -oX scan.xml 192.168.1.1

# JSON output
python netscanner.py -oJ scan.json 192.168.1.1

# HTML report
python netscanner.py -oH scan.html 192.168.1.1

# All formats (creates scan.txt, scan.xml, scan.json, scan.html)
python netscanner.py -oA scan 192.168.1.1
```

### Verbosity
```bash
# Verbose output
python netscanner.py -v 192.168.1.1

# Very verbose
python netscanner.py -vv 192.168.1.1

# Debug output
python netscanner.py -vvv 192.168.1.1

# Quiet mode
python netscanner.py -q 192.168.1.1
```

### Filtering Output
```bash
# Show only open ports
python netscanner.py --open 192.168.1.1

# Show only hosts that are up
python netscanner.py -sn --open 192.168.1.0/24
```

## Real-World Scenarios

### Web Server Audit
```bash
# Comprehensive web server scan
sudo python netscanner.py -sS -sV -p 80,443,8080,8443 \
  --script "http-*" -oA webserver_scan example.com
```

### Network Discovery
```bash
# Discover all hosts on network
python netscanner.py -sn -oA network_discovery 192.168.1.0/24

# Then scan discovered hosts
python netscanner.py -sS -sV -O -T4 -iL discovered_hosts.txt
```

### Vulnerability Assessment
```bash
# Full vulnerability scan
sudo python netscanner.py -sS -sV -O --script vuln \
  -T4 -oA vuln_scan 192.168.1.0/24
```

### Stealth Scan
```bash
# Maximum stealth
sudo python netscanner.py -sS -T0 -f -D RND:10 \
  --randomize-hosts --data-length 25 192.168.1.1
```

### Quick Network Survey
```bash
# Fast scan of common ports
python netscanner.py -F -T4 192.168.1.0/24
```

### Database Server Scan
```bash
# Scan common database ports
python netscanner.py -sV -p 1433,3306,5432,27017,6379 \
  --script "mysql-*,postgresql-*,mongodb-*,redis-*" 192.168.1.0/24
```

### Mail Server Scan
```bash
# Scan mail server ports
python netscanner.py -sV -p 25,110,143,465,587,993,995 \
  --script "smtp-*,pop3-*,imap-*" mail.example.com
```

### IoT Device Discovery
```bash
# Scan for IoT devices
python netscanner.py -sS -p 80,443,8080,8443,554,5000 \
  --script http-headers 192.168.1.0/24
```

## API Usage Examples

### Using cURL

```bash
# Start a scan
curl -X POST http://localhost:5000/api/scan \
  -H "Content-Type: application/json" \
  -d '{
    "target": "192.168.1.1",
    "scan_type": "syn",
    "ports": "1-1000",
    "version_detect": true,
    "os_detect": true
  }'

# Get scan status
curl http://localhost:5000/api/scan/SCAN_ID

# List all scans
curl http://localhost:5000/api/scans

# Delete scan
curl -X DELETE http://localhost:5000/api/scan/SCAN_ID
```

### Using Python Requests

```python
import requests
import time

# Start scan
response = requests.post('http://localhost:5000/api/scan', json={
    'target': '192.168.1.1',
    'scan_type': 'syn',
    'ports': '1-1000',
    'version_detect': True
})

scan_id = response.json()['scan_id']

# Poll for results
while True:
    status = requests.get(f'http://localhost:5000/api/scan/{scan_id}')
    data = status.json()
    
    if data['status'] == 'completed':
        print(data['results'])
        break
    elif data['status'] == 'failed':
        print(f"Scan failed: {data['error']}")
        break
    
    time.sleep(2)
```

## Advanced Techniques

### Scanning Through Proxy
```bash
# Use SOCKS proxy
python netscanner.py --proxy socks4://127.0.0.1:9050 192.168.1.1
```

### IPv6 Scanning
```bash
# Scan IPv6 address
python netscanner.py -6 2001:db8::1

# Scan IPv6 network
python netscanner.py -6 2001:db8::/64
```

### Resume Interrupted Scan
```bash
# Save scan state
python netscanner.py --resume scan_state.txt 192.168.1.0/24

# Resume from saved state
python netscanner.py --resume scan_state.txt
```

### Scripting Integration

```bash
# Scan and process results
python netscanner.py -oJ - 192.168.1.1 | jq '.results[].ports[]'

# Scan multiple targets from file
cat targets.txt | xargs -I {} python netscanner.py -sS {}

# Parallel scanning
parallel -j 10 python netscanner.py -sS ::: $(cat targets.txt)
```

## Best Practices

### 1. Always Get Permission
```bash
# Add warning to scan
python netscanner.py --reason "Authorized security audit" 192.168.1.1
```

### 2. Start with Less Aggressive Scans
```bash
# Start with ping scan
python netscanner.py -sn 192.168.1.0/24

# Then port scan discovered hosts
python netscanner.py -sT -p 1-1000 192.168.1.1
```

### 3. Use Appropriate Timing
```bash
# For production networks, use polite timing
python netscanner.py -T2 192.168.1.0/24

# For test networks, use aggressive timing
python netscanner.py -T4 192.168.1.0/24
```

### 4. Save Results
```bash
# Always save results for later analysis
python netscanner.py -oA scan_$(date +%Y%m%d_%H%M%S) 192.168.1.0/24
```

### 5. Use Safe Mode for Production
```bash
# Enable safe mode
python netscanner.py --safe-mode 192.168.1.0/24
```
