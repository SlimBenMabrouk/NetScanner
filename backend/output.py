"""Output formatting and export"""

import json
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import List
from jinja2 import Template

from backend.scanner import ScanResult


class OutputManager:
    """Manage scan output in various formats"""
    
    def __init__(self, config):
        self.config = config
    
    def print_results(self, results: List[ScanResult]):
        """Print results to console"""
        print("\n" + "="*70)
        print("SCAN RESULTS")
        print("="*70)
        
        for result in results:
            self._print_host(result)
    
    def _print_host(self, result: ScanResult):
        """Print single host result"""
        print(f"\n🎯 Host: {result.ip}")
        
        if result.hostname:
            print(f"   Hostname: {result.hostname}")
        
        print(f"   Status: {result.status.upper()}")
        
        if result.latency:
            print(f"   Latency: {result.latency:.2f}ms")
        
        # OS info
        if result.os_info and result.os_info.get('os') != 'unknown':
            print(f"   OS: {result.os_info['os']} (confidence: {result.os_info['confidence']}%)")
        
        # Ports
        if result.ports:
            print(f"\n   Open Ports ({len(result.ports)}):")
            print(f"   {'PORT':<8} {'STATE':<12} {'SERVICE':<15} {'VERSION':<30}")
            print(f"   {'-'*8} {'-'*12} {'-'*15} {'-'*30}")
            
            for port in result.ports:
                port_str = f"{port['port']}/{port['protocol']}"
                state = port['state']
                service = port.get('service', 'unknown')
                version = port.get('version', '')
                
                print(f"   {port_str:<8} {state:<12} {service:<15} {version:<30}")
        
        # Script results
        if result.script_results:
            print(f"\n   Script Results:")
            for script_name, script_result in result.script_results.items():
                print(f"   📜 {script_name}:")
                self._print_script_result(script_result, indent=6)
        
        print()
    
    def _print_script_result(self, result, indent=0):
        """Print script result recursively"""
        prefix = " " * indent
        
        if isinstance(result, dict):
            for key, value in result.items():
                if isinstance(value, (dict, list)):
                    print(f"{prefix}{key}:")
                    self._print_script_result(value, indent + 2)
                else:
                    print(f"{prefix}{key}: {value}")
        elif isinstance(result, list):
            for item in result:
                print(f"{prefix}- {item}")
        else:
            print(f"{prefix}{result}")
    
    def save_all(self, results: List[ScanResult], base_name: str):
        """Save in all formats"""
        self.save_normal(results, f"{base_name}.txt")
        self.save_json(results, f"{base_name}.json")
        self.save_xml(results, f"{base_name}.xml")
        self.save_html(results, f"{base_name}.html")
    
    def save_normal(self, results: List[ScanResult], filename: str):
        """Save as plain text"""
        with open(filename, 'w') as f:
            f.write("NetScanner Scan Report\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*70 + "\n\n")
            
            for result in results:
                f.write(f"Host: {result.ip}\n")
                if result.hostname:
                    f.write(f"Hostname: {result.hostname}\n")
                f.write(f"Status: {result.status}\n")
                
                if result.os_info:
                    f.write(f"OS: {result.os_info.get('os', 'unknown')}\n")
                
                if result.ports:
                    f.write(f"\nOpen Ports:\n")
                    for port in result.ports:
                        f.write(f"  {port['port']}/{port['protocol']} - {port.get('service', 'unknown')}")
                        if port.get('version'):
                            f.write(f" ({port['version']})")
                        f.write("\n")
                
                f.write("\n" + "-"*70 + "\n\n")
        
        print(f"💾 Saved normal output to {filename}")
    
    def save_json(self, results: List[ScanResult], filename: str):
        """Save as JSON"""
        data = {
            'scan_info': {
                'timestamp': datetime.now().isoformat(),
                'scanner': 'NetScanner',
                'version': '1.0.0'
            },
            'results': [r.to_dict() for r in results]
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"💾 Saved JSON output to {filename}")
    
    def save_xml(self, results: List[ScanResult], filename: str):
        """Save as XML"""
        root = ET.Element('netscan')
        root.set('scanner', 'NetScanner')
        root.set('version', '1.0.0')
        root.set('timestamp', datetime.now().isoformat())
        
        for result in results:
            host = ET.SubElement(root, 'host')
            
            ET.SubElement(host, 'ip').text = result.ip
            if result.hostname:
                ET.SubElement(host, 'hostname').text = result.hostname
            ET.SubElement(host, 'status').text = result.status
            
            if result.os_info:
                os_elem = ET.SubElement(host, 'os')
                os_elem.set('name', result.os_info.get('os', 'unknown'))
                os_elem.set('confidence', str(result.os_info.get('confidence', 0)))
            
            if result.ports:
                ports_elem = ET.SubElement(host, 'ports')
                for port in result.ports:
                    port_elem = ET.SubElement(ports_elem, 'port')
                    port_elem.set('portid', str(port['port']))
                    port_elem.set('protocol', port['protocol'])
                    
                    ET.SubElement(port_elem, 'state').text = port['state']
                    
                    service_elem = ET.SubElement(port_elem, 'service')
                    service_elem.set('name', port.get('service', 'unknown'))
                    if port.get('version'):
                        service_elem.set('version', port['version'])
        
        tree = ET.ElementTree(root)
        tree.write(filename, encoding='utf-8', xml_declaration=True)
        
        print(f"💾 Saved XML output to {filename}")
    
    def save_html(self, results: List[ScanResult], filename: str):
        """Save as HTML report"""
        template = Template(HTML_TEMPLATE)
        
        html = template.render(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            results=results,
            total_hosts=len(results),
            total_open_ports=sum(len(r.ports) for r in results)
        )
        
        with open(filename, 'w') as f:
            f.write(html)
        
        print(f"💾 Saved HTML report to {filename}")


HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>NetScanner Report</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }
        .header {
            background-color: #2c3e50;
            color: white;
            padding: 20px;
            border-radius: 5px;
        }
        .summary {
            background-color: white;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .host {
            background-color: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .host-header {
            font-size: 18px;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }
        th {
            background-color: #34495e;
            color: white;
            padding: 10px;
            text-align: left;
        }
        td {
            padding: 8px;
            border-bottom: 1px solid #ddd;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        .status-up {
            color: #27ae60;
            font-weight: bold;
        }
        .status-down {
            color: #e74c3c;
            font-weight: bold;
        }
        .port-open {
            color: #27ae60;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 NetScanner Report</h1>
        <p>Generated: {{ timestamp }}</p>
    </div>
    
    <div class="summary">
        <h2>Summary</h2>
        <p><strong>Total Hosts Scanned:</strong> {{ total_hosts }}</p>
        <p><strong>Total Open Ports:</strong> {{ total_open_ports }}</p>
    </div>
    
    {% for result in results %}
    <div class="host">
        <div class="host-header">
            🎯 {{ result.ip }}
            {% if result.hostname %}({{ result.hostname }}){% endif %}
        </div>
        
        <p><strong>Status:</strong> <span class="status-{{ result.status }}">{{ result.status.upper() }}</span></p>
        
        {% if result.os_info and result.os_info.os != 'unknown' %}
        <p><strong>OS:</strong> {{ result.os_info.os }} ({{ result.os_info.confidence }}% confidence)</p>
        {% endif %}
        
        {% if result.ports %}
        <h3>Open Ports ({{ result.ports|length }})</h3>
        <table>
            <tr>
                <th>Port</th>
                <th>Protocol</th>
                <th>State</th>
                <th>Service</th>
                <th>Version</th>
            </tr>
            {% for port in result.ports %}
            <tr>
                <td>{{ port.port }}</td>
                <td>{{ port.protocol }}</td>
                <td class="port-{{ port.state }}">{{ port.state }}</td>
                <td>{{ port.service }}</td>
                <td>{{ port.version or '-' }}</td>
            </tr>
            {% endfor %}
        </table>
        {% endif %}
        
        {% if result.script_results %}
        <h3>Script Results</h3>
        <pre>{{ result.script_results }}</pre>
        {% endif %}
    </div>
    {% endfor %}
    
    <div class="summary">
        <p><em>Report generated by NetScanner v1.0.0</em></p>
    </div>
</body>
</html>
"""
