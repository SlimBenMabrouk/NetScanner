# NetScanner Architecture

## Overview

NetScanner is a modular, asynchronous network scanning tool built with Python. It follows a layered architecture with clear separation of concerns.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                     │
├──────────────────┬──────────────────┬──────────────────────┤
│   CLI (netscanner.py)  │  Web UI (React)  │  API (Flask)   │
└──────────────────┴──────────────────┴──────────────────────┘
                            │
┌───────────────────────────┴───────────────────────────────┐
│                    Core Scanner Layer                      │
├────────────────────────────────────────────────────────────┤
│  NetworkScanner (scanner.py)                               │
│  - Orchestrates scanning workflow                          │
│  - Manages async operations                                │
│  - Coordinates sub-modules                                 │
└────────────────────────────────────────────────────────────┘
                            │
┌───────────────────────────┴───────────────────────────────┐
│                  Scanning Modules Layer                    │
├──────────────┬──────────────┬──────────────┬──────────────┤
│ Host         │ Port         │ Service      │ OS           │
│ Discovery    │ Scanner      │ Detector     │ Detector     │
└──────────────┴──────────────┴──────────────┴──────────────┘
                            │
┌───────────────────────────┴───────────────────────────────┐
│                   Support Modules Layer                    │
├──────────────┬──────────────┬──────────────┬──────────────┤
│ Script       │ Output       │ Config       │ Utils        │
│ Engine       │ Manager      │ Manager      │              │
└──────────────┴──────────────┴──────────────┴──────────────┘
                            │
┌───────────────────────────┴───────────────────────────────┐
│                   Network Layer                            │
├────────────────────────────────────────────────────────────┤
│  Scapy (Packet Crafting)  │  Raw Sockets  │  asyncio     │
└────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. User Interface Layer

#### CLI (netscanner.py)
- **Purpose:** Command-line interface for direct scanning
- **Features:**
  - Argument parsing (Nmap-compatible)
  - Progress display
  - Result formatting
- **Technology:** Python argparse, asyncio

#### Web UI (React)
- **Purpose:** Browser-based dashboard
- **Features:**
  - Scan creation and management
  - Real-time progress monitoring
  - Result visualization
  - Network topology graphs
- **Technology:** React, Material-UI, Recharts

#### API Server (Flask)
- **Purpose:** RESTful API for remote scanning
- **Endpoints:**
  - POST /api/scan - Create scan
  - GET /api/scan/<id> - Get scan status
  - GET /api/scans - List scans
  - DELETE /api/scan/<id> - Delete scan
- **Technology:** Flask, Flask-CORS

### 2. Core Scanner Layer

#### NetworkScanner (scanner.py)
Main orchestrator that coordinates the scanning workflow:

```python
class NetworkScanner:
    async def scan(targets):
        1. Host Discovery Phase
           └─> HostDiscovery.is_host_alive()
        
        2. Port Scanning Phase
           └─> PortScanner.scan_ports()
        
        3. Service Detection Phase (if enabled)
           └─> ServiceDetector.detect_service()
        
        4. OS Detection Phase (if enabled)
           └─> OSDetector.detect_os()
        
        5. Script Scanning Phase (if enabled)
           └─> ScriptEngine.run_scripts()
        
        6. Return Results
```

**Key Features:**
- Async/await for concurrent operations
- Semaphore-based rate limiting
- Progress tracking
- Error handling and retry logic

### 3. Scanning Modules

#### Host Discovery (host_discovery.py)
Determines if hosts are alive using multiple techniques:

**Methods:**
1. **ICMP Ping:** Echo request/reply
2. **TCP Ping:** SYN to common ports (80, 443, 22)
3. **UDP Ping:** Probes to common UDP services
4. **ARP Scan:** Layer 2 discovery for local networks

**Implementation:**
```python
async def is_host_alive(ip):
    if await icmp_ping(ip): return True
    if await tcp_ping(ip): return True
    if await udp_ping(ip): return True
    return False
```

#### Port Scanner (port_scanner.py)
Scans ports using various techniques:

**Scan Types:**

1. **TCP SYN Scan (Stealth)**
   ```
   Client → Server: SYN
   Server → Client: SYN-ACK (open) or RST (closed)
   Client → Server: RST (don't complete handshake)
   ```
   - Advantages: Stealthy, fast
   - Requires: Raw socket access (root)

2. **TCP Connect Scan**
   ```
   Client → Server: SYN
   Server → Client: SYN-ACK
   Client → Server: ACK (complete handshake)
   ```
   - Advantages: No special privileges needed
   - Disadvantages: Logged by target

3. **UDP Scan**
   ```
   Client → Server: UDP packet
   Server → Client: ICMP unreachable (closed) or response (open)
   ```
   - Challenges: Slow, unreliable
   - Requires: Patience and retries

**Packet Crafting (Scapy):**
```python
# SYN packet
packet = IP(dst=ip) / TCP(dport=port, flags='S')
response = sr1(packet, timeout=2)

# Check response
if response.haslayer(TCP):
    if response[TCP].flags == 0x12:  # SYN-ACK
        port_is_open()
```

#### Service Detector (service_detector.py)
Identifies services and versions:

**Process:**
1. Connect to open port
2. Send protocol-specific probes
3. Capture banner/response
4. Match against signature database
5. Extract version information

**Signature Database:**
```python
signatures = {
    22: {'service': 'ssh', 'probes': [b'']},
    80: {'service': 'http', 'probes': [b'GET / HTTP/1.0\r\n\r\n']},
    ...
}
```

**Version Parsing:**
- Regex patterns for common services
- Banner analysis
- Protocol-specific handshakes

#### OS Detector (os_detector.py)
Fingerprints operating systems:

**Fingerprinting Techniques:**

1. **TCP/IP Stack Analysis**
   - TTL values (Linux: 64, Windows: 128, Cisco: 255)
   - Window size
   - TCP options order
   - IP flags (DF bit)

2. **Signature Matching**
   ```python
   fingerprint = {
       'ttl': 64,
       'window_size': 5840,
       'tcp_options': ['MSS', 'SACK', 'Timestamp']
   }
   # Match against known OS signatures
   ```

3. **Confidence Scoring**
   - Weight different features
   - Calculate match percentage
   - Return best match with confidence

### 4. Support Modules

#### Script Engine (script_engine.py)
NSE-like plugin system:

**Architecture:**
```python
class ScriptEngine:
    async def run_scripts(ip, ports, script_names):
        for script in script_names:
            result = await load_and_run_script(script)
        return results
```

**Script Categories:**
- **Default:** Basic enumeration
- **Vuln:** Vulnerability checks
- **Exploit:** Exploit verification
- **Custom:** User-defined scripts

**Script Interface:**
```python
async def run(ip, open_ports, config):
    # Script logic
    return {'results': 'data'}
```

#### Output Manager (output.py)
Handles result formatting and export:

**Formats:**
1. **Console:** Colored, formatted text
2. **JSON:** Machine-readable
3. **XML:** Nmap-compatible
4. **HTML:** Interactive report

**Template System:**
- Jinja2 for HTML generation
- Customizable templates
- Embedded CSS/JavaScript

#### Config Manager (config.py)
Manages configuration:

**Timing Templates:**
```python
T0 (Paranoid):  min_rate=1,   max_rate=10,   timeout=10s
T1 (Sneaky):    min_rate=5,   max_rate=50,   timeout=5s
T2 (Polite):    min_rate=10,  max_rate=100,  timeout=3s
T3 (Normal):    min_rate=50,  max_rate=500,  timeout=2s
T4 (Aggressive):min_rate=100, max_rate=1000, timeout=1s
T5 (Insane):    min_rate=500, max_rate=5000, timeout=0.5s
```

**Configuration Sources:**
1. Command-line arguments (highest priority)
2. Config file (config.yaml)
3. Environment variables
4. Defaults (lowest priority)

## Data Flow

### Scan Execution Flow

```
1. User Input
   ↓
2. Parse Arguments → Build Config
   ↓
3. Parse Targets → Expand CIDR/ranges
   ↓
4. Host Discovery (if not skipped)
   ↓
5. Port Scanning (concurrent)
   ↓
6. Service Detection (for open ports)
   ↓
7. OS Detection (if enabled)
   ↓
8. Script Execution (if enabled)
   ↓
9. Result Aggregation
   ↓
10. Output Formatting
   ↓
11. Display/Save Results
```

### Async Execution Model

```python
# Concurrent host scanning
async def scan_hosts(hosts):
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def scan_one(host):
        async with semaphore:
            return await scan_host(host)
    
    tasks = [scan_one(h) for h in hosts]
    return await asyncio.gather(*tasks)
```

**Benefits:**
- Non-blocking I/O
- Efficient resource usage
- Scalable to thousands of targets
- Rate limiting via semaphores

## Security Considerations

### Privilege Management
- SYN scans require root/admin
- Connect scans work without privileges
- Capability-based permissions on Linux

### Evasion Techniques

1. **Packet Fragmentation**
   ```python
   packet = IP(dst=ip, flags='MF') / TCP(...)
   ```

2. **Decoy IPs**
   ```python
   for decoy in decoys:
       send(IP(src=decoy, dst=target) / TCP(...))
   send(IP(src=real_ip, dst=target) / TCP(...))
   ```

3. **Timing Randomization**
   - Variable delays between probes
   - Randomized scan order

4. **MAC Spoofing**
   ```python
   packet = Ether(src=spoofed_mac) / IP(...) / TCP(...)
   ```

### Safe Mode
- Limits scan aggressiveness
- Prevents accidental DoS
- Respects rate limits
- Blocks dangerous operations

## Performance Optimization

### Concurrency
- Async I/O for network operations
- Semaphore-based rate limiting
- Batch processing of targets

### Caching
- DNS resolution cache
- Service signature cache
- OS fingerprint cache

### Resource Management
- Connection pooling
- Memory-efficient data structures
- Garbage collection optimization

## Extensibility

### Plugin System
Scripts can be added without modifying core:

```python
# scripts/custom-check.py
async def run(ip, ports, config):
    # Custom logic
    return results
```

### Custom Output Formats
Add new formatters to OutputManager:

```python
def save_custom(results, filename):
    # Custom format logic
```

### API Extensions
Add new endpoints to API server:

```python
@app.route('/api/custom', methods=['POST'])
def custom_endpoint():
    # Custom logic
```

## Testing Strategy

### Unit Tests
- Test individual components
- Mock network operations
- Verify logic correctness

### Integration Tests
- Test component interactions
- Use test networks
- Verify end-to-end flow

### Performance Tests
- Benchmark scan speeds
- Test concurrency limits
- Measure resource usage

## Deployment

### Standalone
- Single Python script
- Minimal dependencies
- Portable across platforms

### Docker
- Containerized deployment
- Consistent environment
- Easy scaling

### Cloud
- API server on cloud platform
- Distributed scanning
- Centralized management

## Future Enhancements

1. **IPv6 Support**
2. **Distributed Scanning**
3. **Machine Learning for OS Detection**
4. **Advanced Evasion Techniques**
5. **Real-time Collaboration**
6. **Integration with Security Tools**
