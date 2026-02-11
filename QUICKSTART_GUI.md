# NetScanner - GUI Quick Start (5 Minutes!)

## 🚀 Fastest Way to Start - Desktop GUI

### Windows Users (Double-Click!)
1. Double-click `run_gui.bat`
2. Wait 5 seconds for window to open
3. Done! Start scanning!

### Linux/Mac Users
```bash
python netscanner_gui.py
```

---

## 📸 What You'll See

```
╔═══════════════════════════════════════════════════════════════╗
║  🛡️ NetScanner - Advanced Network Security Scanner           ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  ┌─────────────────┐  ┌──────────────────────────────────┐  ║
║  │ Configuration   │  │  📋 Console Output               │  ║
║  │                 │  │  ┌────────────────────────────┐  │  ║
║  │ Target:         │  │  │ [14:30:15] Starting scan   │  │  ║
║  │ [scanme.nmap.org│  │  │ [14:30:16] Scanning...     │  │  ║
║  │                 │  │  │ [14:30:20] Port 22 open    │  │  ║
║  │ Ports:          │  │  │ [14:30:20] Port 80 open    │  │  ║
║  │ [1-1000]        │  │  │ [14:30:21] Scan complete!  │  │  ║
║  │                 │  │  └────────────────────────────┘  │  ║
║  │ Scan Type:      │  │                                  │  ║
║  │ ○ TCP Connect   │  │  📊 Scan Results                │  ║
║  │ ○ TCP SYN       │  │  ┌────────────────────────────┐  │  ║
║  │ ○ UDP Scan      │  │  │ Host: scanme.nmap.org      │  │  ║
║  │                 │  │  │ ├─ Port 22  | ssh          │  │  ║
║  │ Options:        │  │  │ ├─ Port 80  | http         │  │  ║
║  │ ☑ Version       │  │  │ └─ Port 443 | https        │  │  ║
║  │ ☑ OS Detect     │  │  └────────────────────────────┘  │  ║
║  │                 │  │                                  │  ║
║  │ ┌─────────────┐ │  │                                  │  ║
║  │ │ 🔍 Start    │ │  │                                  │  ║
║  │ │    Scan     │ │  │                                  │  ║
║  │ └─────────────┘ │  │                                  │  ║
║  └─────────────────┘  └──────────────────────────────────┘  ║
║                                                               ║
╠═══════════════════════════════════════════════════════════════╣
║  Status: Ready                              [Progress Bar]    ║
╚═══════════════════════════════════════════════════════════════╝
```

---

## ⚡ 30-Second First Scan

### Step 1: Launch
- Windows: Double-click `run_gui.bat`
- Linux/Mac: `python netscanner_gui.py`

### Step 2: Use Default Settings
The GUI opens with safe defaults:
- ✅ Target: `scanme.nmap.org` (legal test target)
- ✅ Ports: `1-1000`
- ✅ Scan Type: TCP Connect (no admin needed)
- ✅ Options: Version detection enabled

### Step 3: Click "Start Scan"
That's it! Watch the results appear in real-time.

---

## 🎯 Common Scans

### Scan 1: Test Website
```
Target: scanme.nmap.org
Ports: 80,443
Scan Type: TCP Connect
Click: 🔍 Start Scan
```
**Result:** See if web server is running

### Scan 2: Check SSH
```
Target: your-server.com
Ports: 22
Scan Type: TCP Connect
Click: 🔍 Start Scan
```
**Result:** Check if SSH is accessible

### Scan 3: Local Network
```
Target: 192.168.1.1
Ports: 1-1000
Scan Type: TCP Connect
Options: ☑ Version, ☑ OS Detect
Click: 🔍 Start Scan
```
**Result:** Full scan of your router

---

## 💡 Tips

### ✅ DO:
- Start with `scanme.nmap.org` for testing
- Use TCP Connect (no admin needed)
- Save results: File → Save Results
- Read console output for details

### ❌ DON'T:
- Scan networks you don't own
- Use all 65535 ports on first try
- Ignore the legal warning
- Scan without permission

---

## 🔧 Troubleshooting

### GUI Won't Start?
```cmd
pip install -r requirements.txt
python netscanner_gui.py
```

### "Admin Required" Error?
- Change scan type to "TCP Connect"
- Or run as Administrator (Windows) / sudo (Linux)

### No Results?
- Check target is online
- Try different ports: `80,443,22`
- Verify internet connection

---

## 📚 Learn More

- **Full GUI Guide:** See `GUI_GUIDE.md`
- **All Features:** See `FEATURES.md`
- **Command Line:** See `README.md`

---

## ⚠️ Legal Notice

**Only scan networks you own or have permission to test!**

Safe targets for practice:
- ✅ `scanme.nmap.org` - Official test server
- ✅ Your own computer: `localhost` or `127.0.0.1`
- ✅ Your home network (with permission)

---

**That's it! You're ready to scan! 🎉**

For detailed instructions, see `GUI_GUIDE.md`
