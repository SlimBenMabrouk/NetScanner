"""Host discovery implementations"""

import asyncio
import socket
import platform

try:
    from scapy.all import IP, ICMP, TCP, UDP, sr1, ARP, Ether, srp
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False

from backend.config import ScanConfig


class HostDiscovery:
    """Host discovery engine"""
    
    def __init__(self, config: ScanConfig):
        self.config = config
        self.timing_params = config.get_timing_params()
    
    async def is_host_alive(self, ip: str) -> bool:
        """Check if host is alive using multiple methods"""
        # Try ICMP ping first
        if await self._icmp_ping(ip):
            return True
        
        # Try TCP SYN to common ports
        if await self._tcp_ping(ip):
            return True
        
        # Try UDP ping
        if await self._udp_ping(ip):
            return True
        
        return False
    
    async def _icmp_ping(self, ip: str) -> bool:
        """ICMP echo request (ping)"""
        if not SCAPY_AVAILABLE:
            # Fallback to system ping
            return await self._system_ping(ip)
        
        try:
            timeout = self.timing_params['timeout']
            
            # Craft ICMP packet
            packet = IP(dst=ip) / ICMP()
            
            # Send and receive
            response = await asyncio.get_event_loop().run_in_executor(
                None, lambda: sr1(packet, timeout=timeout, verbose=0)
            )
            
            if response and response.haslayer(ICMP):
                return response.getlayer(ICMP).type == 0  # Echo reply
                
        except Exception as e:
            if self.config.verbose > 1:
                print(f"    ICMP ping error for {ip}: {e}")
        
        return False
    
    async def _system_ping(self, ip: str) -> bool:
        """Use system ping command"""
        try:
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
            
            await proc.communicate()
            return proc.returncode == 0
            
        except Exception:
            return False
    
    async def _tcp_ping(self, ip: str) -> bool:
        """TCP SYN to common ports"""
        common_ports = [80, 443, 22, 21, 25, 3389]
        timeout = self.timing_params['timeout']
        
        for port in common_ports:
            try:
                if SCAPY_AVAILABLE:
                    # Use SYN packet
                    packet = IP(dst=ip) / TCP(dport=port, flags='S')
                    response = await asyncio.get_event_loop().run_in_executor(
                        None, lambda: sr1(packet, timeout=timeout, verbose=0)
                    )
                    
                    if response and response.haslayer(TCP):
                        return True
                else:
                    # Use connect
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(timeout)
                    result = sock.connect_ex((ip, port))
                    sock.close()
                    
                    if result == 0:
                        return True
                        
            except Exception:
                continue
        
        return False
    
    async def _udp_ping(self, ip: str) -> bool:
        """UDP ping to common ports"""
        if not SCAPY_AVAILABLE:
            return False
        
        common_ports = [53, 161, 123]
        timeout = self.timing_params['timeout']
        
        for port in common_ports:
            try:
                packet = IP(dst=ip) / UDP(dport=port)
                response = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: sr1(packet, timeout=timeout, verbose=0)
                )
                
                # Any response indicates host is up
                if response:
                    return True
                    
            except Exception:
                continue
        
        return False
    
    async def arp_scan(self, network: str) -> list:
        """ARP scan for local network"""
        if not SCAPY_AVAILABLE:
            return []
        
        try:
            # Craft ARP request
            arp = ARP(pdst=network)
            ether = Ether(dst="ff:ff:ff:ff:ff:ff")
            packet = ether / arp
            
            # Send and receive
            result = await asyncio.get_event_loop().run_in_executor(
                None, lambda: srp(packet, timeout=3, verbose=0)[0]
            )
            
            hosts = []
            for sent, received in result:
                hosts.append({
                    'ip': received.psrc,
                    'mac': received.hwsrc
                })
            
            return hosts
            
        except Exception as e:
            if self.config.verbose > 1:
                print(f"    ARP scan error: {e}")
            return []
