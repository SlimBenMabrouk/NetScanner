"""Configuration management for NetScanner"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class TimingTemplate(Enum):
    """Nmap-style timing templates"""
    PARANOID = 0  # T0: Very slow, IDS evasion
    SNEAKY = 1    # T1: Slow, IDS evasion
    POLITE = 2    # T2: Slow, less bandwidth
    NORMAL = 3    # T3: Default
    AGGRESSIVE = 4  # T4: Fast, assumes fast network
    INSANE = 5    # T5: Very fast, may miss results
    
    @classmethod
    def from_level(cls, level: int):
        """Get timing template from level (0-5)"""
        return list(cls)[level]
    
    def get_params(self):
        """Get timing parameters for this template"""
        params = {
            TimingTemplate.PARANOID: {
                'min_rate': 1,
                'max_rate': 10,
                'timeout': 10.0,
                'delay': 5.0
            },
            TimingTemplate.SNEAKY: {
                'min_rate': 5,
                'max_rate': 50,
                'timeout': 5.0,
                'delay': 2.0
            },
            TimingTemplate.POLITE: {
                'min_rate': 10,
                'max_rate': 100,
                'timeout': 3.0,
                'delay': 0.4
            },
            TimingTemplate.NORMAL: {
                'min_rate': 50,
                'max_rate': 500,
                'timeout': 2.0,
                'delay': 0.0
            },
            TimingTemplate.AGGRESSIVE: {
                'min_rate': 100,
                'max_rate': 1000,
                'timeout': 1.0,
                'delay': 0.0
            },
            TimingTemplate.INSANE: {
                'min_rate': 500,
                'max_rate': 5000,
                'timeout': 0.5,
                'delay': 0.0
            }
        }
        return params[self]


@dataclass
class ScanConfig:
    """Scan configuration"""
    # Scan type
    scan_type: str = 'syn'  # syn, connect, udp, ping
    
    # Targets and ports
    ports: str = '1-1000'
    
    # Detection options
    version_detect: bool = False
    os_detect: bool = False
    skip_ping: bool = False
    
    # Script scanning
    run_scripts: bool = False
    scripts: List[str] = field(default_factory=lambda: ['default'])
    script_args: dict = field(default_factory=dict)
    
    # Timing
    timing: TimingTemplate = TimingTemplate.NORMAL
    min_rate: Optional[int] = None
    max_rate: Optional[int] = None
    max_retries: int = 3
    host_timeout: Optional[int] = None
    
    # Evasion
    fragment: bool = False
    decoys: List[str] = field(default_factory=list)
    spoof_mac: Optional[str] = None
    data_length: Optional[int] = None
    randomize_hosts: bool = False
    
    # Output
    verbose: int = 0
    show_only_open: bool = False
    safe_mode: bool = False
    
    # Performance
    max_concurrent: int = 100
    
    def get_timing_params(self):
        """Get timing parameters"""
        params = self.timing.get_params()
        
        # Override with custom values
        if self.min_rate:
            params['min_rate'] = self.min_rate
        if self.max_rate:
            params['max_rate'] = self.max_rate
        if self.host_timeout:
            params['timeout'] = self.host_timeout
            
        return params


# Common port lists
TOP_PORTS = {
    10: [21, 22, 23, 25, 80, 110, 143, 443, 445, 3389],
    20: [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995, 1723, 3306, 3389, 5900, 8080],
    100: list(range(1, 101)),
    1000: list(range(1, 1001))
}


def get_top_ports(n: int) -> List[int]:
    """Get top N ports"""
    if n in TOP_PORTS:
        return TOP_PORTS[n]
    
    # Generate list for other values
    if n <= 1000:
        return list(range(1, n + 1))
    
    # For larger values, use common ports + range
    common = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 
              993, 995, 1723, 3306, 3389, 5900, 8080, 8443, 8888]
    remaining = n - len(common)
    return common + list(range(1024, 1024 + remaining))
