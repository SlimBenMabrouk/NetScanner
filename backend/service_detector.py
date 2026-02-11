"""Service and version detection"""

import asyncio
import socket
import re
from typing import Dict, Any


class ServiceDetector:
    """Service version detection engine"""
    
    def __init__(self, config):
        self.config = config
        self.signatures = self._load_signatures()
    
    def _load_signatures(self) -> Dict[int, Dict[str, Any]]:
        """Load service signatures"""
        return {
            21: {'service': 'ftp', 'probes': [b'', b'HELP\r\n']},
            22: {'service': 'ssh', 'probes': [b'']},
            23: {'service': 'telnet', 'probes': [b'']},
            25: {'service': 'smtp', 'probes': [b'EHLO test\r\n']},
            53: {'service': 'dns', 'probes': []},
            80: {'service': 'http', 'probes': [b'GET / HTTP/1.0\r\n\r\n']},
            110: {'service': 'pop3', 'probes': [b'']},
            143: {'service': 'imap', 'probes': [b'']},
            443: {'service': 'https', 'probes': []},
            445: {'service': 'microsoft-ds', 'probes': []},
            3306: {'service': 'mysql', 'probes': [b'']},
            3389: {'service': 'ms-wbt-server', 'probes': []},
            5432: {'service': 'postgresql', 'probes': [b'']},
            5900: {'service': 'vnc', 'probes': [b'']},
            6379: {'service': 'redis', 'probes': [b'PING\r\n']},
            8080: {'service': 'http-proxy', 'probes': [b'GET / HTTP/1.0\r\n\r\n']},
            27017: {'service': 'mongodb', 'probes': []},
        }
    
    async def detect_service(self, ip: str, port: int, protocol: str = 'tcp') -> Dict[str, Any]:
        """Detect service and version on port"""
        if protocol != 'tcp':
            return {'service': 'unknown', 'version': ''}
        
        # Get signature for port
        sig = self.signatures.get(port, {'service': 'unknown', 'probes': []})
        
        result = {
            'service': sig['service'],
            'version': '',
            'banner': ''
        }
        
        # Try to grab banner
        banner = await self._grab_banner(ip, port, sig['probes'])
        if banner:
            result['banner'] = banner
            result['version'] = self._parse_version(banner, sig['service'])
        
        return result
    
    async def _grab_banner(self, ip: str, port: int, probes: list) -> str:
        """Grab service banner"""
        try:
            # Connect to service
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(ip, port),
                timeout=5.0
            )
            
            # Try each probe
            for probe in probes:
                try:
                    if probe:
                        writer.write(probe)
                        await writer.drain()
                    
                    # Read response
                    data = await asyncio.wait_for(reader.read(1024), timeout=3.0)
                    if data:
                        banner = data.decode('utf-8', errors='ignore').strip()
                        writer.close()
                        await writer.wait_closed()
                        return banner
                        
                except asyncio.TimeoutError:
                    continue
            
            writer.close()
            await writer.wait_closed()
            
        except Exception as e:
            if self.config.verbose > 2:
                print(f"      Banner grab error for {ip}:{port}: {e}")
        
        return ''
    
    def _parse_version(self, banner: str, service: str) -> str:
        """Parse version from banner"""
        patterns = {
            'ssh': r'SSH-[\d\.]+-(\S+)',
            'ftp': r'220[- ].*?(\d+\.\d+[\.\d]*)',
            'http': r'Server: (.+)',
            'smtp': r'220 .* ESMTP (.+)',
            'mysql': r'(\d+\.\d+\.\d+)',
            'redis': r'redis_version:(\S+)',
        }
        
        pattern = patterns.get(service)
        if pattern:
            match = re.search(pattern, banner, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Generic version pattern
        match = re.search(r'(\d+\.\d+[\.\d]*)', banner)
        if match:
            return match.group(1)
        
        return ''
