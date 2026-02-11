"""OS detection and fingerprinting"""

import asyncio
from typing import Dict, Any, List

try:
    from scapy.all import IP, TCP, ICMP, UDP, sr1
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False


class OSDetector:
    """Operating system detection engine"""
    
    def __init__(self, config):
        self.config = config
        self.os_signatures = self._load_os_signatures()
    
    def _load_os_signatures(self) -> Dict[str, Dict[str, Any]]:
        """Load OS fingerprint signatures"""
        return {
            'linux': {
                'ttl': [64],
                'window_size': [5840, 5720, 14600],
                'tcp_options': ['MSS', 'SACK', 'Timestamp', 'NOP', 'WScale']
            },
            'windows': {
                'ttl': [128],
                'window_size': [8192, 16384, 65535],
                'tcp_options': ['MSS', 'NOP', 'WScale', 'SACK', 'Timestamp']
            },
            'macos': {
                'ttl': [64],
                'window_size': [65535],
                'tcp_options': ['MSS', 'NOP', 'WScale', 'NOP', 'NOP', 'Timestamp']
            },
            'freebsd': {
                'ttl': [64],
                'window_size': [65535],
                'tcp_options': ['MSS', 'NOP', 'WScale', 'SACK', 'Timestamp']
            },
            'cisco': {
                'ttl': [255],
                'window_size': [4128],
                'tcp_options': ['MSS']
            }
        }
    
    async def detect_os(self, ip: str, open_ports: List[Dict]) -> Dict[str, Any]:
        """Detect operating system"""
        # Simple TTL-based detection (works without Scapy)
        try:
            import platform
            import subprocess
            
            # Try ping to get TTL
            system = platform.system().lower()
            
            if system == 'windows':
                cmd = f'ping -n 1 -w 1000 {ip}'
            else:
                cmd = f'ping -c 1 -W 1 {ip}'
            
            proc = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, _ = await proc.communicate()
            output = stdout.decode()
            
            # Parse TTL from output
            ttl = None
            if 'ttl=' in output.lower():
                import re
                match = re.search(r'ttl[=\s]+(\d+)', output, re.IGNORECASE)
                if match:
                    ttl = int(match.group(1))
            elif 'TTL=' in output:
                import re
                match = re.search(r'TTL=(\d+)', output)
                if match:
                    ttl = int(match.group(1))
            
            if ttl:
                # Determine OS based on TTL
                if ttl <= 64:
                    os_name = 'Linux/Unix'
                    confidence = 75
                elif ttl <= 128:
                    os_name = 'Windows'
                    confidence = 75
                elif ttl <= 255:
                    os_name = 'Cisco/Network Device'
                    confidence = 70
                else:
                    os_name = 'Unknown'
                    confidence = 0
                
                return {
                    'os': os_name,
                    'confidence': confidence,
                    'details': f'TTL: {ttl}'
                }
        
        except Exception as e:
            if self.config.verbose > 1:
                print(f"      Simple OS detection error: {e}")
        
        # Fallback to Scapy method if available
        if SCAPY_AVAILABLE and open_ports:
            return await self._scapy_detect_os(ip, open_ports)
        
        # Last resort: guess based on common ports
        if open_ports:
            port_numbers = [p['port'] for p in open_ports]
            
            # Windows indicators
            if 3389 in port_numbers or 445 in port_numbers or 135 in port_numbers:
                return {'os': 'Windows', 'confidence': 60, 'details': 'Based on open ports'}
            
            # Linux indicators
            if 22 in port_numbers:
                return {'os': 'Linux/Unix', 'confidence': 55, 'details': 'SSH port open'}
            
            # Web server
            if 80 in port_numbers or 443 in port_numbers:
                return {'os': 'Web Server (Unknown OS)', 'confidence': 40, 'details': 'HTTP/HTTPS detected'}
        
        return {'os': 'Unknown', 'confidence': 0, 'details': 'Unable to determine'}
    
    async def _scapy_detect_os(self, ip: str, open_ports: List[Dict]) -> Dict[str, Any]:
        """Scapy-based OS detection (original method)"""
        if not open_ports:
            return {'os': 'unknown', 'confidence': 0, 'details': 'No open ports'}
        
        # Use first open TCP port
        target_port = None
        for port_info in open_ports:
            if port_info['protocol'] == 'tcp':
                target_port = port_info['port']
                break
        
        if not target_port:
            return {'os': 'unknown', 'confidence': 0, 'details': 'No TCP ports'}
        
        # Perform OS fingerprinting
        fingerprint = await self._get_fingerprint(ip, target_port)
        
        if not fingerprint:
            return {'os': 'unknown', 'confidence': 0, 'details': 'No response'}
        
        # Match against signatures
        os_match = self._match_signature(fingerprint)
        
        return os_match
    
    async def _get_fingerprint(self, ip: str, port: int) -> Dict[str, Any]:
        """Get TCP/IP fingerprint"""
        fingerprint = {}
        
        try:
            # Send SYN packet
            packet = IP(dst=ip) / TCP(dport=port, flags='S')
            
            response = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sr1(packet, timeout=2, verbose=0)
            )
            
            if response and response.haslayer(TCP):
                tcp_layer = response.getlayer(TCP)
                ip_layer = response.getlayer(IP)
                
                # Extract fingerprint features
                fingerprint['ttl'] = ip_layer.ttl
                fingerprint['window_size'] = tcp_layer.window
                fingerprint['tcp_flags'] = tcp_layer.flags
                
                # TCP options
                if tcp_layer.options:
                    fingerprint['tcp_options'] = [opt[0] for opt in tcp_layer.options]
                else:
                    fingerprint['tcp_options'] = []
                
                # IP flags
                fingerprint['ip_flags'] = ip_layer.flags
                
                # DF bit
                fingerprint['df_bit'] = bool(ip_layer.flags & 0x2)
                
        except Exception as e:
            if self.config.verbose > 1:
                print(f"      OS detection error: {e}")
        
        return fingerprint
    
    def _match_signature(self, fingerprint: Dict[str, Any]) -> Dict[str, Any]:
        """Match fingerprint against OS signatures"""
        scores = {}
        
        for os_name, signature in self.os_signatures.items():
            score = 0
            max_score = 0
            
            # TTL matching (most important)
            max_score += 40
            if fingerprint.get('ttl') in signature['ttl']:
                score += 40
            elif any(abs(fingerprint.get('ttl', 0) - ttl) <= 10 for ttl in signature['ttl']):
                score += 20
            
            # Window size matching
            max_score += 30
            if fingerprint.get('window_size') in signature['window_size']:
                score += 30
            elif any(abs(fingerprint.get('window_size', 0) - ws) <= 1000 for ws in signature['window_size']):
                score += 15
            
            # TCP options matching
            max_score += 30
            fp_options = set(fingerprint.get('tcp_options', []))
            sig_options = set(signature['tcp_options'])
            
            if fp_options:
                overlap = len(fp_options & sig_options)
                option_score = (overlap / len(sig_options)) * 30
                score += option_score
            
            # Calculate confidence
            confidence = int((score / max_score) * 100) if max_score > 0 else 0
            scores[os_name] = confidence
        
        # Get best match
        if scores:
            best_os = max(scores, key=scores.get)
            confidence = scores[best_os]
            
            # Add details
            details = f"TTL: {fingerprint.get('ttl')}, Window: {fingerprint.get('window_size')}"
            
            return {
                'os': best_os,
                'confidence': confidence,
                'details': details,
                'all_matches': scores
            }
        
        return {'os': 'unknown', 'confidence': 0, 'details': 'No match'}
