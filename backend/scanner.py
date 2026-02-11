"""Core network scanner implementation"""

import asyncio
import time
import random
from typing import List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime

from backend.config import ScanConfig
from backend.utils import parse_ports, format_duration
from backend.port_scanner import PortScanner
from backend.host_discovery import HostDiscovery
from backend.service_detector import ServiceDetector
from backend.os_detector import OSDetector
from backend.script_engine import ScriptEngine


@dataclass
class ScanResult:
    """Result of scanning a single host"""
    ip: str
    hostname: str = ''
    status: str = 'unknown'  # up, down, unknown
    ports: List[Dict[str, Any]] = field(default_factory=list)
    os_info: Dict[str, Any] = field(default_factory=dict)
    latency: float = 0.0
    scan_time: float = 0.0
    script_results: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'ip': self.ip,
            'hostname': self.hostname,
            'status': self.status,
            'ports': self.ports,
            'os_info': self.os_info,
            'latency': self.latency,
            'scan_time': self.scan_time,
            'script_results': self.script_results
        }


class NetworkScanner:
    """Main network scanner class"""
    
    def __init__(self, config: ScanConfig):
        self.config = config
        self.host_discovery = HostDiscovery(config)
        self.port_scanner = PortScanner(config)
        self.service_detector = ServiceDetector(config)
        self.os_detector = OSDetector(config)
        self.script_engine = ScriptEngine(config)
        
        self.start_time = None
        self.end_time = None
        
    async def scan(self, targets: List[str]) -> List[ScanResult]:
        """Scan multiple targets"""
        self.start_time = time.time()
        
        print(f"🔍 Starting scan at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⚙️  Scan type: {self.config.scan_type.upper()}")
        print(f"⏱️  Timing: {self.config.timing.name}")
        
        # Randomize if requested
        if self.config.randomize_hosts:
            random.shuffle(targets)
        
        # Host discovery phase
        if not self.config.skip_ping and self.config.scan_type != 'ping':
            print(f"\n📡 Phase 1: Host Discovery ({len(targets)} targets)")
            alive_hosts = await self._discover_hosts(targets)
            print(f"✅ Found {len(alive_hosts)} alive host(s)")
        else:
            alive_hosts = targets
        
        if not alive_hosts:
            print("❌ No alive hosts found")
            return []
        
        # Port scanning phase
        if self.config.scan_type != 'ping':
            print(f"\n🔎 Phase 2: Port Scanning")
            results = await self._scan_hosts(alive_hosts)
        else:
            # Ping scan only
            results = [ScanResult(ip=ip, status='up') for ip in alive_hosts]
        
        self.end_time = time.time()
        duration = self.end_time - self.start_time
        
        print(f"\n⏱️  Scan completed in {format_duration(duration)}")
        
        return results
    
    async def _discover_hosts(self, targets: List[str]) -> List[str]:
        """Discover alive hosts"""
        tasks = []
        semaphore = asyncio.Semaphore(self.config.max_concurrent)
        
        async def check_host(ip):
            async with semaphore:
                is_alive = await self.host_discovery.is_host_alive(ip)
                if is_alive:
                    print(f"  ✓ {ip} is up")
                return ip if is_alive else None
        
        tasks = [check_host(ip) for ip in targets]
        results = await asyncio.gather(*tasks)
        
        return [ip for ip in results if ip]
    
    async def _scan_hosts(self, hosts: List[str]) -> List[ScanResult]:
        """Scan ports on alive hosts"""
        results = []
        semaphore = asyncio.Semaphore(self.config.max_concurrent)
        
        async def scan_host(ip):
            async with semaphore:
                return await self._scan_single_host(ip)
        
        tasks = [scan_host(ip) for ip in hosts]
        results = await asyncio.gather(*tasks)
        
        return results
    
    async def _scan_single_host(self, ip: str) -> ScanResult:
        """Scan a single host"""
        start = time.time()
        result = ScanResult(ip=ip, status='up')
        
        print(f"\n🎯 Scanning {ip}...")
        
        # Resolve hostname
        try:
            import socket
            result.hostname = socket.gethostbyaddr(ip)[0]
        except:
            result.hostname = ''
        
        # Parse ports
        ports = parse_ports(self.config.ports)
        print(f"  Scanning {len(ports)} port(s)...")
        
        # Port scan
        open_ports = await self.port_scanner.scan_ports(ip, ports)
        
        if open_ports:
            print(f"  ✅ Found {len(open_ports)} open port(s)")
            
            # Service detection
            if self.config.version_detect:
                print(f"  🔍 Detecting services...")
                for port_info in open_ports:
                    service_info = await self.service_detector.detect_service(
                        ip, port_info['port'], port_info['protocol']
                    )
                    port_info.update(service_info)
            
            result.ports = open_ports
            
            # OS detection
            if self.config.os_detect:
                print(f"  🖥️  Detecting OS...")
                result.os_info = await self.os_detector.detect_os(ip, open_ports)
            
            # Script scanning
            if self.config.run_scripts:
                print(f"  📜 Running scripts...")
                result.script_results = await self.script_engine.run_scripts(
                    ip, open_ports, self.config.scripts
                )
        else:
            print(f"  ℹ️  No open ports found")
        
        result.scan_time = time.time() - start
        return result
