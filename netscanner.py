#!/usr/bin/env python3
"""
NetScanner - Advanced Network Scanning Tool
Main CLI entry point
"""

import sys
import asyncio
import argparse
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from backend.scanner import NetworkScanner
from backend.output import OutputManager
from backend.utils import parse_targets, parse_ports, validate_privileges
from backend.config import ScanConfig, TimingTemplate


BANNER = """
╔═══════════════════════════════════════════════════════════╗
║              NetScanner v1.0.0                            ║
║         Advanced Network Scanning Tool                    ║
╚═══════════════════════════════════════════════════════════╝

⚠️  WARNING: Unauthorized scanning is illegal!
   Only scan networks you own or have permission to test.
"""


def create_parser():
    """Create argument parser with Nmap-like options"""
    parser = argparse.ArgumentParser(
        description="NetScanner - Network scanning and reconnaissance tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  netscanner.py 192.168.1.1
  netscanner.py -sS -p 1-1000 192.168.1.0/24
  netscanner.py -A -T4 example.com
  netscanner.py -sV --script vuln 192.168.1.1
        """
    )
    
    # Target specification
    parser.add_argument('targets', nargs='+', help='Target IP, domain, or CIDR range')
    
    # Scan techniques
    scan_group = parser.add_argument_group('Scan Techniques')
    scan_group.add_argument('-sS', '--syn-scan', action='store_true',
                           help='TCP SYN scan (stealth)')
    scan_group.add_argument('-sT', '--connect-scan', action='store_true',
                           help='TCP Connect scan')
    scan_group.add_argument('-sU', '--udp-scan', action='store_true',
                           help='UDP scan')
    scan_group.add_argument('-sn', '--ping-scan', action='store_true',
                           help='Ping scan (no port scan)')
    scan_group.add_argument('-Pn', '--skip-ping', action='store_true',
                           help='Skip host discovery')
    
    # Port specification
    port_group = parser.add_argument_group('Port Specification')
    port_group.add_argument('-p', '--ports', default='1-1000',
                           help='Port range (e.g., 22,80,443 or 1-1000)')
    port_group.add_argument('--top-ports', type=int,
                           help='Scan N most common ports')
    port_group.add_argument('-F', '--fast', action='store_true',
                           help='Fast scan (top 100 ports)')
    
    # Service/Version detection
    detect_group = parser.add_argument_group('Service/Version Detection')
    detect_group.add_argument('-sV', '--version-detect', action='store_true',
                             help='Probe open ports for service/version info')
    detect_group.add_argument('-O', '--os-detect', action='store_true',
                             help='Enable OS detection')
    detect_group.add_argument('-A', '--aggressive', action='store_true',
                             help='Aggressive scan (OS, version, scripts)')
    
    # Script scanning
    script_group = parser.add_argument_group('Script Scanning')
    script_group.add_argument('--script', help='Run scripts (e.g., vuln,exploit)')
    script_group.add_argument('--script-args', help='Script arguments')
    
    # Timing and performance
    timing_group = parser.add_argument_group('Timing and Performance')
    timing_group.add_argument('-T', '--timing', type=int, choices=range(6),
                             help='Timing template (0-5, higher is faster)')
    timing_group.add_argument('--min-rate', type=int,
                             help='Minimum packets per second')
    timing_group.add_argument('--max-rate', type=int,
                             help='Maximum packets per second')
    timing_group.add_argument('--max-retries', type=int, default=3,
                             help='Maximum probe retries')
    timing_group.add_argument('--host-timeout', type=int,
                             help='Host timeout in seconds')
    
    # Firewall/IDS evasion
    evasion_group = parser.add_argument_group('Firewall/IDS Evasion')
    evasion_group.add_argument('-f', '--fragment', action='store_true',
                              help='Fragment packets')
    evasion_group.add_argument('-D', '--decoy', help='Decoy IPs (comma-separated)')
    evasion_group.add_argument('--spoof-mac', help='Spoof MAC address')
    evasion_group.add_argument('--data-length', type=int,
                              help='Append random data to packets')
    evasion_group.add_argument('--randomize-hosts', action='store_true',
                              help='Randomize target scan order')
    
    # Output
    output_group = parser.add_argument_group('Output')
    output_group.add_argument('-oN', '--output-normal', help='Normal output file')
    output_group.add_argument('-oX', '--output-xml', help='XML output file')
    output_group.add_argument('-oJ', '--output-json', help='JSON output file')
    output_group.add_argument('-oH', '--output-html', help='HTML output file')
    output_group.add_argument('-oA', '--output-all', help='Output all formats (base name)')
    output_group.add_argument('-v', '--verbose', action='count', default=0,
                             help='Increase verbosity')
    output_group.add_argument('--open', action='store_true',
                             help='Show only open ports')
    
    # Misc
    parser.add_argument('--safe-mode', action='store_true',
                       help='Enable safe mode (limited aggressiveness)')
    parser.add_argument('--version', action='version', version='NetScanner 1.0.0')
    
    return parser


def build_config(args):
    """Build scan configuration from arguments"""
    config = ScanConfig()
    
    # Scan type
    if args.aggressive:
        config.scan_type = 'syn'
        config.version_detect = True
        config.os_detect = True
        config.run_scripts = True
    elif args.syn_scan:
        config.scan_type = 'syn'
    elif args.connect_scan:
        config.scan_type = 'connect'
    elif args.udp_scan:
        config.scan_type = 'udp'
    elif args.ping_scan:
        config.scan_type = 'ping'
    else:
        config.scan_type = 'syn'  # Default
    
    # Ports
    if args.top_ports:
        config.ports = f'top-{args.top_ports}'
    elif args.fast:
        config.ports = 'top-100'
    else:
        config.ports = args.ports
    
    # Detection
    config.version_detect = args.version_detect or args.aggressive
    config.os_detect = args.os_detect or args.aggressive
    config.skip_ping = args.skip_ping
    
    # Scripts
    if args.script or args.aggressive:
        config.run_scripts = True
        config.scripts = args.script.split(',') if args.script else ['default']
    
    # Timing
    if args.timing is not None:
        config.timing = TimingTemplate.from_level(args.timing)
    if args.min_rate:
        config.min_rate = args.min_rate
    if args.max_rate:
        config.max_rate = args.max_rate
    if args.max_retries:
        config.max_retries = args.max_retries
    if args.host_timeout:
        config.host_timeout = args.host_timeout
    
    # Evasion
    config.fragment = args.fragment
    if args.decoy:
        config.decoys = args.decoy.split(',')
    config.spoof_mac = args.spoof_mac
    config.data_length = args.data_length
    config.randomize_hosts = args.randomize_hosts
    
    # Output
    config.verbose = args.verbose
    config.show_only_open = args.open
    config.safe_mode = args.safe_mode
    
    return config


async def main():
    """Main entry point"""
    print(BANNER)
    
    # Parse arguments
    parser = create_parser()
    args = parser.parse_args()
    
    # Validate privileges
    if not validate_privileges(args):
        print("❌ Error: This scan requires root/administrator privileges")
        print("   Run with sudo (Linux/Mac) or as Administrator (Windows)")
        return 1
    
    # Parse targets
    try:
        targets = parse_targets(args.targets)
        print(f"📡 Scanning {len(targets)} target(s)...\n")
    except Exception as e:
        print(f"❌ Error parsing targets: {e}")
        return 1
    
    # Build configuration
    config = build_config(args)
    
    # Create scanner
    scanner = NetworkScanner(config)
    
    # Run scan
    try:
        results = await scanner.scan(targets)
        
        # Output results
        output_mgr = OutputManager(config)
        
        # Console output
        output_mgr.print_results(results)
        
        # File outputs
        if args.output_all:
            output_mgr.save_all(results, args.output_all)
        else:
            if args.output_normal:
                output_mgr.save_normal(results, args.output_normal)
            if args.output_json:
                output_mgr.save_json(results, args.output_json)
            if args.output_xml:
                output_mgr.save_xml(results, args.output_xml)
            if args.output_html:
                output_mgr.save_html(results, args.output_html)
        
        print(f"\n✅ Scan complete! Scanned {len(results)} host(s)")
        return 0
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Scan interrupted by user")
        return 130
    except Exception as e:
        print(f"\n❌ Error during scan: {e}")
        if config.verbose > 0:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
