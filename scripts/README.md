# NetScanner Scripts

This directory contains NSE-like scanning scripts for vulnerability detection and service enumeration.

## Script Structure

Each script should implement a `run()` function:

```python
async def run(ip: str, open_ports: list, config) -> dict:
    """
    Run script against target
    
    Args:
        ip: Target IP address
        open_ports: List of open ports with service info
        config: Scan configuration
    
    Returns:
        Dictionary with script results
    """
    # Your script logic here
    return {'result': 'data'}
```

## Available Scripts

### Default Scripts
- `http-headers.py` - Enumerate HTTP headers
- `ssh-auth.py` - Check SSH authentication methods
- `ftp-anon.py` - Test for anonymous FTP access

### Vulnerability Scripts
- `http-vuln-cve.py` - Check for common HTTP vulnerabilities
- `smb-vuln.py` - SMB vulnerability checks
- `ssl-vuln.py` - SSL/TLS vulnerability checks

### Exploit Scripts
- `http-shellshock.py` - Test for Shellshock vulnerability
- `smb-ms17-010.py` - Test for EternalBlue (MS17-010)

## Creating Custom Scripts

1. Create a new Python file in this directory
2. Implement the `run()` async function
3. Use the script with `--script your-script-name`

Example:

```python
# scripts/custom-check.py
import asyncio

async def run(ip, open_ports, config):
    results = {}
    
    # Your custom logic
    for port_info in open_ports:
        if port_info['service'] == 'http':
            # Do something with HTTP ports
            results[port_info['port']] = {'custom': 'data'}
    
    return results
```

Usage:
```bash
python netscanner.py --script custom-check 192.168.1.1
```
