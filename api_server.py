#!/usr/bin/env python3
"""
NetScanner API Server
RESTful API for remote scanning
"""

import sys
import asyncio
import uuid
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS
from threading import Thread

sys.path.insert(0, str(Path(__file__).parent / "backend"))

from backend.scanner import NetworkScanner
from backend.config import ScanConfig
from backend.utils import parse_targets, parse_ports


app = Flask(__name__)
CORS(app)

# Store active scans
scans = {}


class ScanTask:
    """Represents a scan task"""
    def __init__(self, scan_id, targets, config):
        self.scan_id = scan_id
        self.targets = targets
        self.config = config
        self.status = 'pending'
        self.progress = 0
        self.results = []
        self.error = None
        self.start_time = datetime.now()
        self.end_time = None


def run_scan_async(scan_task):
    """Run scan in background"""
    async def _run():
        try:
            scan_task.status = 'running'
            scanner = NetworkScanner(scan_task.config)
            scan_task.results = await scanner.scan(scan_task.targets)
            scan_task.status = 'completed'
        except Exception as e:
            scan_task.status = 'failed'
            scan_task.error = str(e)
        finally:
            scan_task.end_time = datetime.now()
    
    asyncio.run(_run())


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'version': '1.0.0'})


@app.route('/api/scan', methods=['POST'])
def create_scan():
    """Create new scan"""
    data = request.json
    
    # Validate input
    if 'target' not in data:
        return jsonify({'error': 'Target required'}), 400
    
    try:
        # Parse targets
        targets = parse_targets([data['target']])
        
        # Build config
        config = ScanConfig()
        config.scan_type = data.get('scan_type', 'syn')
        config.ports = data.get('ports', '1-1000')
        config.version_detect = data.get('version_detect', False)
        config.os_detect = data.get('os_detect', False)
        config.run_scripts = data.get('run_scripts', False)
        
        # Create scan task
        scan_id = str(uuid.uuid4())
        scan_task = ScanTask(scan_id, targets, config)
        scans[scan_id] = scan_task
        
        # Start scan in background
        thread = Thread(target=run_scan_async, args=(scan_task,))
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'scan_id': scan_id,
            'status': 'pending',
            'targets': len(targets)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/scan/<scan_id>', methods=['GET'])
def get_scan(scan_id):
    """Get scan status and results"""
    if scan_id not in scans:
        return jsonify({'error': 'Scan not found'}), 404
    
    scan_task = scans[scan_id]
    
    response = {
        'scan_id': scan_id,
        'status': scan_task.status,
        'progress': scan_task.progress,
        'start_time': scan_task.start_time.isoformat(),
        'targets': len(scan_task.targets)
    }
    
    if scan_task.end_time:
        response['end_time'] = scan_task.end_time.isoformat()
        response['duration'] = (scan_task.end_time - scan_task.start_time).total_seconds()
    
    if scan_task.status == 'completed':
        response['results'] = [r.to_dict() for r in scan_task.results]
    
    if scan_task.error:
        response['error'] = scan_task.error
    
    return jsonify(response)


@app.route('/api/scans', methods=['GET'])
def list_scans():
    """List all scans"""
    scan_list = []
    
    for scan_id, scan_task in scans.items():
        scan_list.append({
            'scan_id': scan_id,
            'status': scan_task.status,
            'targets': len(scan_task.targets),
            'start_time': scan_task.start_time.isoformat()
        })
    
    return jsonify({'scans': scan_list})


@app.route('/api/scan/<scan_id>', methods=['DELETE'])
def delete_scan(scan_id):
    """Delete scan"""
    if scan_id not in scans:
        return jsonify({'error': 'Scan not found'}), 404
    
    del scans[scan_id]
    return jsonify({'message': 'Scan deleted'})


if __name__ == '__main__':
    print("""
╔═══════════════════════════════════════════════════════════╗
║         NetScanner API Server                             ║
╚═══════════════════════════════════════════════════════════╝

API Endpoints:
  POST   /api/scan          - Create new scan
  GET    /api/scan/<id>     - Get scan status/results
  GET    /api/scans         - List all scans
  DELETE /api/scan/<id>     - Delete scan
  GET    /api/health        - Health check

Server running on http://localhost:5000
    """)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
