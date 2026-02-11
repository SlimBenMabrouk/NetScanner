"""NSE-like script scanning engine"""

import asyncio
import importlib
import os
from pathlib import Path
from typing import Dict, Any, List


class ScriptEngine:
    """Script scanning engine"""
    
    def __init__(self, config):
        self.config = config
        self.scripts_dir = Path(__file__).parent.parent / 'scripts'
        self.loaded_scripts = {}
    
    async def run_scripts(self, ip: str, open_ports: List[Dict], script_names: List[str]) -> Dict[str, Any]:
        """Run scripts against target"""
        results = {}
        
        # Load scripts
        for script_name in script_names:
            if script_name == 'default':
                # Run default scripts
                scripts_to_run = ['http-headers', 'ssh-auth', 'ftp-anon']
            elif script_name == 'vuln':
                # Run vulnerability scripts
                scripts_to_run = ['http-vuln-cve', 'smb-vuln', 'ssl-vuln']
            elif script_name == 'exploit':
                # Run exploit scripts
                scripts_to_run = ['http-shellshock', 'smb-ms17-010']
            else:
                scripts_to_run = [script_name]
            
            # Execute scripts
            for script in scripts_to_run:
                try:
                    result = await self._run_script(script, ip, open_ports)
                    if result:
                        results[script] = result
                except Exception as e:
                    if self.config.verbose > 1:
                        print(f"      Script {script} error: {e}")
        
        return results
    
    async def _run_script(self, script_name: str, ip: str, open_ports: List[Dict]) -> Any:
        """Run a single script"""
        # Check if script file exists
        script_file = self.scripts_dir / f"{script_name}.py"
        
        if not script_file.exists():
            # Use built-in script
            return await self._run_builtin_script(script_name, ip, open_ports)
        
        # Load and execute custom script
        try:
            spec = importlib.util.spec_from_file_location(script_name, script_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            if hasattr(module, 'run'):
                return await module.run(ip, open_ports, self.config)
        except Exception as e:
            if self.config.verbose > 1:
                print(f"      Error loading script {script_name}: {e}")
        
        return None
    
    async def _run_builtin_script(self, script_name: str, ip: str, open_ports: List[Dict]) -> Any:
        """Run built-in scripts"""
        
        if script_name == 'http-headers':
            return await self._http_headers(ip, open_ports)
        elif script_name == 'ssh-auth':
            return await self._ssh_auth(ip, open_ports)
        elif script_name == 'ftp-anon':
            return await self._ftp_anon(ip, open_ports)
        elif script_name == 'http-vuln-cve':
            return await self._http_vuln_check(ip, open_ports)
        elif script_name == 'smb-vuln':
            return await self._smb_vuln_check(ip, open_ports)
        elif script_name == 'ssl-vuln':
            return await self._ssl_vuln_check(ip, open_ports)
        
        return None
    
    async def _http_headers(self, ip: str, open_ports: List[Dict]) -> Dict[str, Any]:
        """Check HTTP headers"""
        import aiohttp
        
        http_ports = [p['port'] for p in open_ports if p.get('service') in ['http', 'https', 'http-proxy']]
        
        if not http_ports:
            return None
        
        results = {}
        
        for port in http_ports:
            try:
                protocol = 'https' if port == 443 else 'http'
                url = f"{protocol}://{ip}:{port}/"
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, timeout=aiohttp.ClientTimeout(total=5), ssl=False) as response:
                        results[port] = {
                            'status': response.status,
                            'headers': dict(response.headers),
                            'server': response.headers.get('Server', 'Unknown')
                        }
            except Exception as e:
                if self.config.verbose > 2:
                    print(f"        HTTP headers error for port {port}: {e}")
        
        return results if results else None
    
    async def _ssh_auth(self, ip: str, open_ports: List[Dict]) -> Dict[str, Any]:
        """Check SSH authentication methods"""
        ssh_ports = [p['port'] for p in open_ports if p.get('service') == 'ssh']
        
        if not ssh_ports:
            return None
        
        results = {}
        
        for port in ssh_ports:
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=5.0
                )
                
                # Read SSH banner
                banner = await asyncio.wait_for(reader.read(1024), timeout=3.0)
                banner_str = banner.decode('utf-8', errors='ignore').strip()
                
                results[port] = {
                    'banner': banner_str,
                    'version': banner_str.split('-')[1] if '-' in banner_str else 'Unknown'
                }
                
                writer.close()
                await writer.wait_closed()
                
            except Exception as e:
                if self.config.verbose > 2:
                    print(f"        SSH auth error for port {port}: {e}")
        
        return results if results else None
    
    async def _ftp_anon(self, ip: str, open_ports: List[Dict]) -> Dict[str, Any]:
        """Check for anonymous FTP"""
        ftp_ports = [p['port'] for p in open_ports if p.get('service') == 'ftp']
        
        if not ftp_ports:
            return None
        
        results = {}
        
        for port in ftp_ports:
            try:
                reader, writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=5.0
                )
                
                # Read banner
                banner = await asyncio.wait_for(reader.read(1024), timeout=3.0)
                
                # Try anonymous login
                writer.write(b'USER anonymous\r\n')
                await writer.drain()
                response = await asyncio.wait_for(reader.read(1024), timeout=3.0)
                
                if b'230' in response or b'331' in response:
                    results[port] = {
                        'anonymous_login': True,
                        'banner': banner.decode('utf-8', errors='ignore').strip()
                    }
                
                writer.close()
                await writer.wait_closed()
                
            except Exception as e:
                if self.config.verbose > 2:
                    print(f"        FTP anon error for port {port}: {e}")
        
        return results if results else None
    
    async def _http_vuln_check(self, ip: str, open_ports: List[Dict]) -> Dict[str, Any]:
        """Check for common HTTP vulnerabilities"""
        import aiohttp
        
        http_ports = [p['port'] for p in open_ports if p.get('service') in ['http', 'https']]
        
        if not http_ports:
            return None
        
        results = {}
        
        for port in http_ports:
            vulns = []
            
            try:
                protocol = 'https' if port == 443 else 'http'
                url = f"{protocol}://{ip}:{port}/"
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, timeout=aiohttp.ClientTimeout(total=5), ssl=False) as response:
                        headers = response.headers
                        
                        # Check for missing security headers
                        if 'X-Frame-Options' not in headers:
                            vulns.append('Missing X-Frame-Options header (Clickjacking)')
                        
                        if 'X-Content-Type-Options' not in headers:
                            vulns.append('Missing X-Content-Type-Options header')
                        
                        if 'Strict-Transport-Security' not in headers and protocol == 'https':
                            vulns.append('Missing HSTS header')
                        
                        if 'Content-Security-Policy' not in headers:
                            vulns.append('Missing CSP header')
                        
                        # Check server version disclosure
                        server = headers.get('Server', '')
                        if any(ver in server.lower() for ver in ['apache/2.2', 'nginx/1.0', 'iis/6.0']):
                            vulns.append(f'Outdated server version: {server}')
                
                if vulns:
                    results[port] = {'vulnerabilities': vulns}
                    
            except Exception as e:
                if self.config.verbose > 2:
                    print(f"        HTTP vuln check error for port {port}: {e}")
        
        return results if results else None
    
    async def _smb_vuln_check(self, ip: str, open_ports: List[Dict]) -> Dict[str, Any]:
        """Check for SMB vulnerabilities"""
        smb_ports = [p['port'] for p in open_ports if p['port'] in [139, 445]]
        
        if not smb_ports:
            return None
        
        # Placeholder for SMB vulnerability checks
        # Would require SMB protocol implementation
        return {'note': 'SMB vulnerability scanning requires additional libraries'}
    
    async def _ssl_vuln_check(self, ip: str, open_ports: List[Dict]) -> Dict[str, Any]:
        """Check for SSL/TLS vulnerabilities"""
        import ssl
        
        ssl_ports = [p['port'] for p in open_ports if p.get('service') in ['https', 'ssl', 'tls']]
        
        if not ssl_ports:
            return None
        
        results = {}
        
        for port in ssl_ports:
            vulns = []
            
            try:
                context = ssl.create_default_context()
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
                
                # Try to connect with different SSL versions
                for protocol_name, protocol in [('SSLv2', ssl.PROTOCOL_SSLv23), ('SSLv3', ssl.PROTOCOL_SSLv23)]:
                    try:
                        with socket.create_connection((ip, port), timeout=5) as sock:
                            with context.wrap_socket(sock) as ssock:
                                if ssock.version() in ['SSLv2', 'SSLv3']:
                                    vulns.append(f'Insecure protocol {ssock.version()} supported')
                    except:
                        pass
                
                if vulns:
                    results[port] = {'vulnerabilities': vulns}
                    
            except Exception as e:
                if self.config.verbose > 2:
                    print(f"        SSL vuln check error for port {port}: {e}")
        
        return results if results else None
