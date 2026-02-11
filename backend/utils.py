"""Utility functions for NetScanner"""

import re
import socket
import ipaddress
import platform
import os
from typing import List, Union


def parse_targets(targets: List[str]) -> List[str]:
    """Parse target specifications into list of IPs"""
    result = []
    
    for target in targets:
        # Check if CIDR notation
        if '/' in target:
            try:
                network = ipaddress.ip_network(target, strict=False)
                result.extend([str(ip) for ip in network.hosts()])
            except ValueError as e:
                raise ValueError(f"Invalid CIDR notation: {target}") from e
        
        # Check if IP range (e.g., 192.168.1.1-10)
        elif '-' in target and not target.count('-') > 1:
            try:
                base, end = target.rsplit('.', 1)
                if '-' in end:
                    start_num, end_num = end.split('-')
                    for i in range(int(start_num), int(end_num) + 1):
                        result.append(f"{base}.{i}")
                else:
                    result.append(target)
            except ValueError:
                result.append(target)
        
        # Check if domain name
        elif not is_valid_ip(target):
            try:
                ip = socket.gethostbyname(target)
                result.append(ip)
            except socket.gaierror as e:
                raise ValueError(f"Cannot resolve hostname: {target}") from e
        
        # Single IP
        else:
            if is_valid_ip(target):
                result.append(target)
            else:
                raise ValueError(f"Invalid target: {target}")
    
    return result


def parse_ports(port_spec: str) -> List[int]:
    """Parse port specification into list of ports"""
    ports = []
    
    # If empty or None, use top 1000 ports (like Nmap default)
    if not port_spec or port_spec.strip() == '':
        from backend.config import get_top_ports
        return get_top_ports(1000)
    
    port_spec = port_spec.strip()
    
    # Handle top-ports
    if port_spec.startswith('top-'):
        from backend.config import get_top_ports
        n = int(port_spec.split('-')[1])
        return get_top_ports(n)
    
    # Parse comma-separated and ranges
    for part in port_spec.split(','):
        part = part.strip()
        
        if not part:  # Skip empty parts
            continue
        
        if '-' in part:
            # Port range
            try:
                start, end = map(int, part.split('-'))
                if start < 1 or end > 65535 or start > end:
                    raise ValueError(f"Invalid port range: {part}")
                ports.extend(range(start, end + 1))
            except ValueError as e:
                raise ValueError(f"Invalid port range: {part}") from e
        else:
            # Single port
            try:
                port = int(part)
                if port < 1 or port > 65535:
                    raise ValueError(f"Port out of range: {port}")
                ports.append(port)
            except ValueError as e:
                raise ValueError(f"Invalid port: {part}") from e
    
    # If no valid ports parsed, use top 1000
    if not ports:
        from backend.config import get_top_ports
        return get_top_ports(1000)
    
    return sorted(set(ports))


def is_valid_ip(ip: str) -> bool:
    """Check if string is valid IP address"""
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False


def validate_privileges(args) -> bool:
    """Check if user has required privileges for scan type"""
    # SYN scan requires raw socket access (root/admin)
    if hasattr(args, 'syn_scan') and args.syn_scan:
        return is_privileged()
    
    if hasattr(args, 'aggressive') and args.aggressive:
        return is_privileged()
    
    # Connect scan doesn't require privileges
    return True


def is_privileged() -> bool:
    """Check if running with elevated privileges"""
    system = platform.system()
    
    if system == 'Windows':
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except:
            return False
    else:
        # Unix-like systems
        return os.geteuid() == 0


def format_mac(mac: str) -> str:
    """Format MAC address to standard format"""
    mac = mac.replace(':', '').replace('-', '').replace('.', '')
    return ':'.join(mac[i:i+2] for i in range(0, 12, 2))


def get_service_name(port: int, protocol: str = 'tcp') -> str:
    """Get service name for port"""
    try:
        return socket.getservbyport(port, protocol)
    except:
        return 'unknown'


def calculate_timeout(timing_template) -> float:
    """Calculate timeout based on timing template"""
    params = timing_template.get_params()
    return params['timeout']


def generate_random_ip() -> str:
    """Generate random IP address for decoy"""
    import random
    return '.'.join(str(random.randint(1, 254)) for _ in range(4))


def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """Split list into chunks"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def format_bytes(bytes_val: int) -> str:
    """Format bytes to human readable"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_val < 1024.0:
            return f"{bytes_val:.2f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.2f} TB"


def format_duration(seconds: float) -> str:
    """Format duration to human readable"""
    if seconds < 60:
        return f"{seconds:.2f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.0f}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"
