"""
Unit tests for NetScanner
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from backend.scanner import NetworkScanner, ScanResult
from backend.config import ScanConfig, TimingTemplate
from backend.utils import parse_targets, parse_ports, is_valid_ip


class TestUtils:
    """Test utility functions"""
    
    def test_parse_single_ip(self):
        """Test parsing single IP"""
        result = parse_targets(['192.168.1.1'])
        assert result == ['192.168.1.1']
    
    def test_parse_cidr(self):
        """Test parsing CIDR notation"""
        result = parse_targets(['192.168.1.0/30'])
        assert len(result) == 2  # .1 and .2 (not .0 and .3)
    
    def test_parse_ports_single(self):
        """Test parsing single port"""
        result = parse_ports('80')
        assert result == [80]
    
    def test_parse_ports_range(self):
        """Test parsing port range"""
        result = parse_ports('80-85')
        assert result == [80, 81, 82, 83, 84, 85]
    
    def test_parse_ports_mixed(self):
        """Test parsing mixed port specification"""
        result = parse_ports('22,80-82,443')
        assert result == [22, 80, 81, 82, 443]
    
    def test_is_valid_ip(self):
        """Test IP validation"""
        assert is_valid_ip('192.168.1.1') == True
        assert is_valid_ip('256.1.1.1') == False
        assert is_valid_ip('example.com') == False


class TestConfig:
    """Test configuration management"""
    
    def test_default_config(self):
        """Test default configuration"""
        config = ScanConfig()
        assert config.scan_type == 'syn'
        assert config.ports == '1-1000'
        assert config.timing == TimingTemplate.NORMAL
    
    def test_timing_templates(self):
        """Test timing templates"""
        config = ScanConfig()
        config.timing = TimingTemplate.AGGRESSIVE
        params = config.get_timing_params()
        assert params['min_rate'] == 100
        assert params['max_rate'] == 1000
    
    def test_custom_timing(self):
        """Test custom timing override"""
        config = ScanConfig()
        config.min_rate = 50
        config.max_rate = 500
        params = config.get_timing_params()
        assert params['min_rate'] == 50
        assert params['max_rate'] == 500


class TestScanResult:
    """Test scan result handling"""
    
    def test_scan_result_creation(self):
        """Test creating scan result"""
        result = ScanResult(ip='192.168.1.1')
        assert result.ip == '192.168.1.1'
        assert result.status == 'unknown'
        assert result.ports == []
    
    def test_scan_result_to_dict(self):
        """Test converting result to dictionary"""
        result = ScanResult(
            ip='192.168.1.1',
            status='up',
            ports=[{'port': 80, 'state': 'open'}]
        )
        data = result.to_dict()
        assert data['ip'] == '192.168.1.1'
        assert data['status'] == 'up'
        assert len(data['ports']) == 1


@pytest.mark.asyncio
class TestScanner:
    """Test scanner functionality"""
    
    async def test_scanner_creation(self):
        """Test creating scanner instance"""
        config = ScanConfig()
        scanner = NetworkScanner(config)
        assert scanner.config == config
    
    async def test_scan_localhost(self):
        """Test scanning localhost"""
        config = ScanConfig()
        config.ports = '80'
        config.scan_type = 'connect'
        config.skip_ping = True
        
        scanner = NetworkScanner(config)
        results = await scanner.scan(['127.0.0.1'])
        
        assert len(results) == 1
        assert results[0].ip == '127.0.0.1'


class TestPortScanner:
    """Test port scanning"""
    
    @pytest.mark.asyncio
    async def test_connect_scan(self):
        """Test TCP connect scan"""
        from backend.port_scanner import PortScanner
        
        config = ScanConfig()
        config.scan_type = 'connect'
        scanner = PortScanner(config)
        
        # Scan localhost port 80 (may or may not be open)
        results = await scanner.scan_ports('127.0.0.1', [80])
        assert isinstance(results, list)


class TestHostDiscovery:
    """Test host discovery"""
    
    @pytest.mark.asyncio
    async def test_localhost_alive(self):
        """Test that localhost is detected as alive"""
        from backend.host_discovery import HostDiscovery
        
        config = ScanConfig()
        discovery = HostDiscovery(config)
        
        is_alive = await discovery.is_host_alive('127.0.0.1')
        assert is_alive == True


class TestServiceDetector:
    """Test service detection"""
    
    @pytest.mark.asyncio
    async def test_service_signatures(self):
        """Test service signature loading"""
        from backend.service_detector import ServiceDetector
        
        config = ScanConfig()
        detector = ServiceDetector(config)
        
        assert 80 in detector.signatures
        assert detector.signatures[80]['service'] == 'http'


class TestOSDetector:
    """Test OS detection"""
    
    def test_os_signatures(self):
        """Test OS signature loading"""
        from backend.os_detector import OSDetector
        
        config = ScanConfig()
        detector = OSDetector(config)
        
        assert 'linux' in detector.os_signatures
        assert 'windows' in detector.os_signatures


class TestScriptEngine:
    """Test script engine"""
    
    @pytest.mark.asyncio
    async def test_script_engine_creation(self):
        """Test creating script engine"""
        from backend.script_engine import ScriptEngine
        
        config = ScanConfig()
        engine = ScriptEngine(config)
        
        assert engine.config == config


class TestOutput:
    """Test output formatting"""
    
    def test_output_manager_creation(self):
        """Test creating output manager"""
        from backend.output import OutputManager
        
        config = ScanConfig()
        output = OutputManager(config)
        
        assert output.config == config
    
    def test_json_output(self, tmp_path):
        """Test JSON output"""
        from backend.output import OutputManager
        
        config = ScanConfig()
        output = OutputManager(config)
        
        results = [ScanResult(ip='192.168.1.1', status='up')]
        output_file = tmp_path / "test.json"
        
        output.save_json(results, str(output_file))
        assert output_file.exists()


# Integration tests
@pytest.mark.asyncio
class TestIntegration:
    """Integration tests"""
    
    async def test_full_scan_workflow(self):
        """Test complete scan workflow"""
        config = ScanConfig()
        config.scan_type = 'connect'
        config.ports = '80'
        config.skip_ping = True
        config.version_detect = False
        config.os_detect = False
        config.run_scripts = False
        
        scanner = NetworkScanner(config)
        results = await scanner.scan(['127.0.0.1'])
        
        assert len(results) > 0
        assert results[0].ip == '127.0.0.1'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
