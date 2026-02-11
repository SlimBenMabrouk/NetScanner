# NetScanner - Interface Comparison

NetScanner provides **4 different ways** to use it. Choose what works best for you!

---

## 🎨 1. Desktop GUI (Recommended for Beginners)

### Launch
```cmd
run_gui.bat          # Windows
python netscanner_gui.py  # Linux/Mac
```

### What You Get
- ✅ Full graphical interface
- ✅ Point-and-click operation
- ✅ Visual results display
- ✅ Real-time progress
- ✅ No command line needed
- ✅ No browser needed
- ✅ Works offline

### Best For
- 👤 Beginners
- 👤 Visual learners
- 👤 One-time scans
- 👤 Desktop users

### Screenshot
```
┌─────────────────────────────────────────┐
│  🛡️ NetScanner                          │
├──────────────┬──────────────────────────┤
│ Config Panel │  Results Display         │
│              │                          │
│ [Target]     │  📋 Console | 📊 Results │
│ [Ports]      │                          │
│ [Options]    │  [Real-time output]      │
│              │                          │
│ [Start Scan] │                          │
└──────────────┴──────────────────────────┘
```

---

## 💻 2. Command Line Interface (CLI)

### Launch
```bash
python netscanner.py [options] target
```

### What You Get
- ✅ Full control via arguments
- ✅ Scriptable/automatable
- ✅ Fast and efficient
- ✅ Works over SSH
- ✅ Nmap-compatible syntax

### Best For
- 👨‍💻 Advanced users
- 👨‍💻 Automation/scripting
- 👨‍💻 Remote servers
- 👨‍💻 CI/CD pipelines

### Example
```bash
# Basic scan
python netscanner.py scanme.nmap.org

# Advanced scan
python netscanner.py -sS -A -T4 -oA results 192.168.1.0/24
```

---

## 🌐 3. Web Dashboard (Browser-Based)

### Launch
```bash
# Terminal 1: Start API
python api_server.py

# Terminal 2: Start frontend
cd frontend
npm install
npm start
```

### What You Get
- ✅ Browser-based interface
- ✅ Multi-user support
- ✅ Remote access
- ✅ Modern React UI
- ✅ Real-time updates
- ✅ Scan history

### Best For
- 🌍 Remote teams
- 🌍 Multiple users
- 🌍 Web integration
- 🌍 Cloud deployment

### Access
Open browser: `http://localhost:3000`

---

## 🔌 4. REST API (Programmatic)

### Launch
```bash
python api_server.py
```

### What You Get
- ✅ RESTful endpoints
- ✅ JSON responses
- ✅ Integration-ready
- ✅ Background scanning
- ✅ Stateful operations

### Best For
- 🔧 Developers
- 🔧 Custom integrations
- 🔧 Automation tools
- 🔧 Third-party apps

### Example
```bash
# Create scan
curl -X POST http://localhost:5000/api/scan \
  -H "Content-Type: application/json" \
  -d '{"target": "192.168.1.1", "scan_type": "syn"}'

# Get results
curl http://localhost:5000/api/scan/scan_id_123
```

---

## 📊 Comparison Table

| Feature | Desktop GUI | CLI | Web UI | API |
|---------|-------------|-----|--------|-----|
| **Ease of Use** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ |
| **Visual Interface** | ✅ Yes | ❌ No | ✅ Yes | ❌ No |
| **Setup Required** | ⚡ None | ⚡ None | 🔧 npm install | 🔧 Flask |
| **Automation** | ❌ No | ✅ Yes | ⚠️ Limited | ✅ Yes |
| **Remote Access** | ❌ No | ✅ SSH | ✅ Yes | ✅ Yes |
| **Multi-User** | ❌ No | ❌ No | ✅ Yes | ✅ Yes |
| **Offline Use** | ✅ Yes | ✅ Yes | ❌ No | ❌ No |
| **Real-time Output** | ✅ Yes | ✅ Yes | ✅ Yes | ⚠️ Polling |
| **Save Results** | ✅ Menu | ✅ Files | ✅ Export | ✅ JSON |
| **Learning Curve** | 📚 Easy | 📚 Medium | 📚 Easy | 📚 Hard |

---

## 🎯 Which One Should I Use?

### Choose Desktop GUI if:
- ✅ You're new to network scanning
- ✅ You want a visual interface
- ✅ You prefer clicking over typing
- ✅ You're doing occasional scans
- ✅ You don't want to learn commands

### Choose CLI if:
- ✅ You're comfortable with terminals
- ✅ You need to automate scans
- ✅ You're working on remote servers
- ✅ You want maximum control
- ✅ You're familiar with Nmap

### Choose Web UI if:
- ✅ You need remote access
- ✅ Multiple people will use it
- ✅ You want a modern web interface
- ✅ You're deploying to cloud
- ✅ You need scan history

### Choose API if:
- ✅ You're building integrations
- ✅ You need programmatic access
- ✅ You're creating custom tools
- ✅ You want to embed scanning
- ✅ You're a developer

---

## 🚀 Quick Start Guide

### For Beginners
1. Use **Desktop GUI**
2. Run `run_gui.bat` (Windows) or `python netscanner_gui.py`
3. Enter `scanme.nmap.org` as target
4. Click "Start Scan"
5. See `GUI_GUIDE.md` for details

### For Advanced Users
1. Use **CLI**
2. Run `python netscanner.py --help`
3. Try `python netscanner.py -sT scanme.nmap.org`
4. See `README.md` for all options

### For Teams
1. Use **Web UI**
2. Start API: `python api_server.py`
3. Start frontend: `cd frontend && npm start`
4. Open `http://localhost:3000`

### For Developers
1. Use **API**
2. Start server: `python api_server.py`
3. Read API docs in `api_server.py`
4. Make HTTP requests to endpoints

---

## 📁 File Reference

### Desktop GUI
- `netscanner_gui.py` - Main GUI application
- `run_gui.bat` - Windows launcher
- `GUI_GUIDE.md` - Complete GUI documentation
- `QUICKSTART_GUI.md` - 5-minute quick start

### Command Line
- `netscanner.py` - CLI entry point
- `README.md` - Full CLI documentation
- `EXAMPLES.md` - Usage examples

### Web Interface
- `api_server.py` - Backend API
- `frontend/` - React application
- `docker-compose.yml` - Easy deployment

### Documentation
- `INTERFACES.md` - This file
- `FEATURES.md` - All features
- `ARCHITECTURE.md` - Technical details
- `INSTALL.md` - Installation guide

---

## 💡 Pro Tips

### Mix and Match
You can use multiple interfaces:
```bash
# Run API in background
python api_server.py &

# Use CLI for quick scans
python netscanner.py -sT localhost

# Use GUI for detailed analysis
python netscanner_gui.py
```

### Save and Share
All interfaces can export results:
- **GUI**: File → Save Results
- **CLI**: `-oJ results.json`
- **Web**: Export button
- **API**: GET `/api/scan/<id>`

### Learn Progressively
1. Start with **GUI** (easiest)
2. Try **CLI** for more control
3. Explore **Web UI** for teams
4. Use **API** for automation

---

## 🎓 Learning Path

### Week 1: GUI Basics
- Launch desktop GUI
- Run basic scans
- Understand results
- Save outputs

### Week 2: CLI Power
- Learn command syntax
- Try different scan types
- Use output formats
- Create scripts

### Week 3: Web Deployment
- Set up web interface
- Configure API
- Share with team
- Monitor scans

### Week 4: API Integration
- Make API calls
- Parse JSON results
- Build custom tools
- Automate workflows

---

## ⚠️ Important Notes

### All Interfaces Require:
- Python 3.9+
- Dependencies: `pip install -r requirements.txt`
- Legal permission to scan targets

### Admin/Root Required For:
- TCP SYN scans (`-sS`)
- Raw packet operations
- Some OS detection features

### No Admin Required For:
- TCP Connect scans (`-sT`)
- Service detection
- Most GUI operations

---

## 📞 Getting Help

### GUI Issues
- See `GUI_GUIDE.md`
- Check `QUICKSTART_GUI.md`

### CLI Issues
- Run `python netscanner.py --help`
- See `README.md`
- Check `EXAMPLES.md`

### Web/API Issues
- Check `api_server.py` comments
- See `frontend/README.md`
- Review `docker-compose.yml`

### General Issues
- Read `INSTALL.md`
- Check `TROUBLESHOOTING.md`
- Open GitHub issue

---

**Choose your interface and start scanning! 🛡️**

All interfaces provide the same powerful scanning capabilities - just pick the one that fits your workflow!
