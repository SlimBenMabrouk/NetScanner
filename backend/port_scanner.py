"""Port scanning implementations"""

import asyncio
import socket
import struct
import random
from typing import List, Dict, Any

try:
    from scapy.all import IP, TCP, UDP, ICMP, sr1, sr, send, RandShort
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False

from backend.config import ScanConfig


class PortScanner:
    """Port scanning engine"""
    
    def __init__(self, config: ScanConfig):
        self.config = config
        self.timing_params = config.get_timing_params()
        
    async def scan_ports(self, ip: str, ports: List[int]) -> List[Dict[str, Any]]:
        """Scan ports on target"""
        if self.config.scan_type == 'syn':
            return await self._syn_scan(ip, ports)
        elif self.config.scan_type == 'connect':
            return await self._connect_scan(ip, ports)
        elif self.config.scan_type == 'udp':
            return await self._udp_scan(ip, ports)
        else:
            return await self._connect_scan(ip, ports)
    
    async def _syn_scan(self, ip: str, ports: List[int]) -> List[Dict[str, Any]]:
        """TCP SYN (stealth) scan"""
        if not SCAPY_AVAILABLE:
            print("  ⚠️  Scapy not available, falling back to connect scan")
            return await self._connect_scan(ip, ports)
        
        open_ports = []
        timeout = self.timing_params['timeout']
        
        # Rate limiting
        delay = 1.0 / self.timing_params['max_rate'] if self.timing_params['max_rate'] else 0
        
        for port in ports:
            try:
                # Craft SYN packet
                src_port = random.randint(1024, 65535)
                
                if self.config.fragment:
                    # Fragment packet for evasion
                    packet = IP(dst=ip, flags='MF') / TCP(sport=src_port, dport=port, flags='S')
                else:
                    packet = IP(dst=ip) / TCP(sport=src_port, dport=port, flags='S')
                
                # Add random data if specified
                if self.config.data_length:
                    packet = packet / ('X' * self.config.data_length)
                
                # Send and receive
                response = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: sr1(packet, timeout=timeout, verbose=0)
                )
                
                if response:
                    if response.haslayer(TCP):
                        tcp_layer = response.getlayer(TCP)
                        if tcp_layer.flags == 0x12:  # SYN-ACK
                            open_ports.append({
                                'port': port,
                                'state': 'open',
                                'protocol': 'tcp',
                                'service': socket.getservbyport(port, 'tcp') if port < 1024 else 'unknown'
                            })
                            
                            # Send RST to close connection (stealth)
                            rst_packet = IP(dst=ip) / TCP(sport=src_port, dport=port, flags='R')
                            send(rst_packet, verbose=0)
                
                # Rate limiting
                if delay > 0:
                    await asyncio.sleep(delay)
                    
            except Exception as e:
                if self.config.verbose > 1:
                    print(f"    Error scanning port {port}: {e}")
        
        return open_ports
    
    async def _connect_scan(self, ip: str, ports: List[int]) -> List[Dict[str, Any]]:
        """TCP Connect scan"""
        open_ports = []
        timeout = self.timing_params['timeout']
        
        async def check_port(port):
            try:
                # Create socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(timeout)
                
                # Try to connect
                result = sock.connect_ex((ip, port))
                sock.close()
                
                if result == 0:
                    try:
                        service = socket.getservbyport(port, 'tcp')
                    except:
                        service = 'unknown'
                    
                    return {
                        'port': port,
                        'state': 'open',
                        'protocol': 'tcp',
                        'service': service
                    }
            except Exception as e:
                if self.config.verbose > 1:
                    print(f"    Error scanning port {port}: {e}")
            
            return None
        
        # Scan ports concurrently
        tasks = [check_port(port) for port in ports]
        results = await asyncio.gather(*tasks)
        
        open_ports = [r for r in results if r]
        return open_ports
    
    async def _udp_scan(self, ip: str, ports: List[int]) -> List[Dict[str, Any]]:
        """UDP scan"""
        if not SCAPY_AVAILABLE:
            print("  ⚠️  Scapy required for UDP scanning")
            return []
        
        open_ports = []
        timeout = self.timing_params['timeout']
        
        for port in ports:
            try:
                # Craft UDP packet
                packet = IP(dst=ip) / UDP(dport=port)
                
                # Send and receive
                response = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: sr1(packet, timeout=timeout, verbose=0)
                )
                
                # UDP is tricky - no response might mean open or filtered
                if response is None:
                    # Likely open or filtered
                    open_ports.append({
                        'port': port,
                        'state': 'open|filtered',
                        'protocol': 'udp',
                        'service': socket.getservbyport(port, 'udp') if port < 1024 else 'unknown'
                    })
                elif response.haslayer(ICMP):
                    icmp_type = response.getlayer(ICMP).type
                    if icmp_type == 3:  # Destination unreachable
                        # Port is closed
                        pass
                else:
                    # Got UDP response - port is open
                    open_ports.append({
                        'port': port,
                        'state': 'open',
                        'protocol': 'udp',
                        'service': socket.getservbyport(port, 'udp') if port < 1024 else 'unknown'
                    })
                
            except Exception as e:
                if self.config.verbose > 1:
                    print(f"    Error scanning UDP port {port}: {e}")
        
        return open_ports
