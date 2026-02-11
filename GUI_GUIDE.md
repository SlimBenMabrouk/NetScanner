# NetScanner - Graphical Interface Guide

## 🎨 Desktop GUI Application

NetScanner now includes a **full graphical desktop application** - no command line or browser needed!

---

## 🚀 Quick Start

### Windows
1. Double-click `run_gui.bat`
2. Wait for the GUI to open
3. Start scanning!

### Linux/Mac
```bash
python netscanner_gui.py
```

---

## 📸 Interface Overview

### Main Window Layout

```
┌─────────────────────────────────────────────────────────────┐
│  🛡️ NetScanner - Advanced Network Security Scanner          │
├──────────────────┬──────────────────────────────────────────┤
│                  │                                           │
│  Configuration   │         Results Display                   │
│  Panel           │                                           │
│                  │  ┌─────────────────────────────────────┐ │
│  • Target        │  │ 📋 Console Output | 📊 Scan Results │ │
│  • Ports         │  │                                     │ │
│  • Scan Type     │  │  [Real-time output and results]    │ │
│  • Options       │  │                                     │ │
│  • Timing        │  │                                     │ │
│                  │  └─────────────────────────────────────┘ │
│  [Start Scan]    │                                           │
│  [Stop Scan]     │                                           │
│                  │                                           │
└──────────────────┴──────────────────────────────────────────┘
│  Status: Ready                                    [Progress] │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 How to Use

### Step 1: Enter Target
In the **Target** field, enter:
- Single IP: `192.168.1.1`
- Domain: `scanme.nmap.org`
- CIDR range: `192.168.1.0/24`
- IP range: `192.168.1.1-50`

### Step 2: Configure Ports
In the **Ports** field, enter:
- Specific ports: `22,80,443`
- Port range: `1-1000`
- All ports: `1-65535`

### Step 3: Select Scan Type
Choose one:
- ✅ **TCP Connect** - Works without admin rights (recommended for beginners)
- 🔒 **TCP SYN** - Stealth scan (requires admin/root)
- 📡 **UDP Scan** - Scan UDP ports
- 🔍 **Ping Scan** - Host discovery only

### Step 4: Enable Detection Options
Check boxes for:
- ✅ **Service Version Detection** - Identify service versions
- ✅ **OS Detection** - Detect operating system
- ⚠️ **Run Security Scripts** - Check for vulnerabilities

### Step 5: Choose Timing
Select speed:
- **T0 (Paranoid)** - Slowest, most stealthy
- **T1 (Sneaky)** - Slow
- **T2 (Polite)** - Moderate
- **T3 (Normal)** - Default, balanced ⭐
- **T4 (Aggressive)** - Fast
- **T5 (Insane)** - Fastest

### Step 6: Start Scan
Click the **🔍 Start Scan** button!

---

## 📊 Understanding Results

### Console Output Tab
Shows real-time scan progress:
```
[14:30:15] 🔍 Starting scan of scanme.nmap.org
[14:30:15] 📡 Targets: 1
[14:30:15] ⚙️  Scan Type: CONNECT
[14:30:15] 🔌 Ports: 1-1000
[14:30:16] 
[14:30:20] 🖥️  Host: 45.33.32.156
[14:30:20]    Open Ports: 3
[14:30:20]       Port 22/tcp - ssh (OpenSSH 6.6.1p1)
[14:30:20]       Port 80/tcp - http (Apache httpd 2.4.7)
[14:30:20]       Port 443/tcp - https
[14:30:21] ✅ Scan Complete!
```

### Scan Results Tab
Shows structured results in a tree view:
```
📊 Scan Results
├─ 45.33.32.156 (scanme.nmap.org)
│  ├─ Port 22   | open | ssh    | OpenSSH 6.6.1p1
│  ├─ Port 80   | open | http   | Apache httpd 2.4.7
│  └─ Port 443  | open | https  |
```

**Color Coding:**
- 🟢 Green = Open port
- 🔴 Red = Closed port
- 🟠 Orange = Filtered port

---

## 💾 Saving Results

### Method 1: Menu Bar
1. Click **File** → **Save Results**
2. Choose location and filename
3. Click **Save**

### Method 2: Copy from Console
1. Select text in Console Output tab
2. Right-click → Copy
3. Paste into any text editor

---

## ⚙️ Menu Options

### File Menu
- **Save Results** - Export scan results
- **Load Config** - Load saved configuration
- **Exit** - Close application

### Scan Menu
- **Start Scan** - Begin scanning
- **Stop Scan** - Abort current scan
- **Clear Results** - Clear all output

### Help Menu
- **Documentation** - View help
- **About** - About NetScanner

---

## 🎓 Example Scans

### Beginner: Safe Test Scan
```
Target: scanme.nmap.org
Ports: 22,80,443
Scan Type: TCP Connect
Options: ✅ Service Version Detection
Timing: T3 (Normal)
```
Click **Start Scan**

### Intermediate: Network Range
```
Target: 192.168.1.0/24
Ports: 1-1000
Scan Type: TCP Connect
Options: ✅ Service Version, ✅ OS Detection
Timing: T4 (Aggressive)
```

### Advanced: Full Scan (Requires Admin)
```
Target: 192.168.1.1
Ports: 1-65535
Scan Type: TCP SYN
Options: ✅ All options enabled
Timing: T4 (Aggressive)
```
**Note:** Run as Administrator/root for SYN scans

---

## 🔧 Troubleshooting

### "Scan requires admin privileges"
**Problem:** Trying to use TCP SYN scan without admin rights

**Solution:**
- **Windows:** Right-click `run_gui.bat` → "Run as administrator"
- **Linux/Mac:** Run with `sudo python netscanner_gui.py`
- **Or:** Use "TCP Connect" scan type instead (no admin needed)

### "Target not found"
**Problem:** Invalid target format

**Solution:**
- Check IP address format: `192.168.1.1`
- Verify domain name: `example.com`
- Ensure CIDR notation: `192.168.1.0/24`

### "No ports found"
**Problem:** All ports are closed or filtered

**Solution:**
- Try different ports: `80,443,22,21,25`
- Check if target is online
- Verify firewall isn't blocking

### GUI won't start
**Problem:** Missing dependencies

**Solution:**
```cmd
pip install -r requirements.txt
```

---

## 🎨 Interface Features

### Visual Elements
- ✅ **Color-coded console** - Green text on dark background
- ✅ **Progress bar** - Shows scan activity
- ✅ **Status bar** - Current operation status
- ✅ **Tabbed interface** - Console and Results views
- ✅ **Tree view** - Hierarchical results display
- ✅ **Buttons** - Large, easy-to-click controls

### Keyboard Shortcuts
- **Ctrl+S** - Save results (when implemented)
- **Ctrl+Q** - Quit application
- **F1** - Help
- **Esc** - Stop scan

---

## ⚠️ Important Notes

### Legal Warning
**Only scan networks you own or have explicit permission to test!**

Unauthorized network scanning is illegal in most jurisdictions. This tool is for:
- ✅ Your own networks
- ✅ Authorized security testing
- ✅ Educational purposes with permission
- ✅ Testing on `scanme.nmap.org` (legal test target)

### Safe Testing
Use these legal targets for practice:
- `scanme.nmap.org` - Official Nmap test server
- `testphp.vulnweb.com` - Vulnerable web app for testing
- Your own local network (192.168.x.x)

### Performance Tips
1. **Start small** - Test with 100 ports first
2. **Use appropriate timing** - T3 for most cases
3. **Enable only needed options** - Faster scans
4. **Scan local networks** - Faster than internet targets

---

## 🆚 GUI vs Command Line

### Use GUI When:
- ✅ You prefer visual interfaces
- ✅ You want real-time visual feedback
- ✅ You're new to network scanning
- ✅ You need to save/export results easily

### Use Command Line When:
- ✅ You need automation/scripting
- ✅ You're running on a server (no GUI)
- ✅ You want maximum control
- ✅ You're integrating with other tools

---

## 📚 Additional Resources

- **README.md** - Full documentation
- **EXAMPLES.md** - Command-line examples
- **ARCHITECTURE.md** - Technical details
- **QUICKSTART.md** - Quick start guide

---

## 🎉 Tips for Best Results

1. **Test First** - Always test on `scanme.nmap.org` first
2. **Start Simple** - Use TCP Connect before trying SYN scans
3. **Be Patient** - Large scans take time
4. **Save Results** - Export important findings
5. **Read Output** - Console shows detailed progress
6. **Check Permissions** - Ensure you have authorization

---

## 🐛 Known Issues

- Some antivirus software may flag the scanner (false positive)
- Windows Firewall may prompt for network access
- Admin rights required for SYN scans
- Large scans (65535 ports) can take hours

---

## 📞 Support

- **Documentation:** See README.md
- **Issues:** GitHub Issues
- **Help:** Click Help → Documentation in the GUI

---

**Version:** 1.0.0  
**Last Updated:** 2024  
**Interface:** Desktop GUI (tkinter)

**Enjoy scanning! 🛡️**
