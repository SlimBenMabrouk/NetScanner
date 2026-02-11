# NetScanner GUI - Quick Reference

## 🚀 START HERE

### Launch the GUI:
```bash
python netscanner_gui.py
```
Or double-click: `run_gui.bat` (Windows)

---

## 🎯 COMMON TASKS

### 1. Scan a Website
1. Enter target: `scanme.nmap.org`
2. Leave ports empty (uses top 1000)
3. Click **START SCAN**

### 2. Discover Your Network
1. Click **DISCOVER LOCAL NETWORK**
2. Wait 1-2 minutes
3. Right-click any device → Quick Scan

### 3. Test Localhost
1. Click **TEST SCAN (Localhost)**
2. Verifies scanner is working

### 4. Scan Specific Ports
1. Enter target: `192.168.1.1`
2. Enter ports: `22,80,443`
3. Click **START SCAN**

### 5. Detect Operating System
1. Enter target
2. ✅ Check "OS Detection"
3. Leave ports empty or specify
4. Click **START SCAN**
5. View OS info in results

---

## 🔌 PORT EXAMPLES

| Input | Result |
|-------|--------|
| (empty) | Top 1000 ports (Nmap default) |
| `80` | Port 80 only |
| `22,80,443` | Three specific ports |
| `1-100` | Ports 1 through 100 |
| `22,80,443,8000-9000` | Mixed (specific + range) |

---

## ⏱️ TIMING TEMPLATES

| Template | Speed | Use Case |
|----------|-------|----------|
| T0 (Paranoid) | Very Slow | IDS evasion |
| T1 (Sneaky) | Slow | Stealth scanning |
| T2 (Polite) | Slow | Low bandwidth |
| T3 (Normal) ⭐ | Medium | Default, balanced |
| T4 (Aggressive) | Fast | Fast networks |
| T5 (Insane) | Very Fast | Very fast networks |

**Recommended:** T3 for normal use, T4 for faster scans

---

## 🔍 SCAN TYPES

| Type | Admin Required | Speed | Use Case |
|------|----------------|-------|----------|
| TCP Connect ⭐ | No | Medium | Default, works everywhere |
| TCP SYN | Yes | Fast | Stealth scanning |
| UDP | No | Slow | UDP services |
| Ping Only | No | Very Fast | Host discovery |

**Recommended:** TCP Connect (no admin needed)

---

## 🖱️ RIGHT-CLICK MENU

Right-click any device in results:
- 🔍 **Scan This Host** - Set as target
- 🔍 **Quick Scan** - Scan common ports
- 🔍 **Full Scan** - All 65535 ports (slow!)
- 📋 **Copy IP** - Copy to clipboard
- 📋 **Copy Hostname** - Copy hostname
- 🌐 **Open in Browser** - HTTP/HTTPS
- ℹ️ **Show Details** - More info

---

## 💡 TIPS

### For Speed:
- Use T4 timing
- Scan fewer ports: `21,22,80,443,3389,8080`
- Use TCP Connect scan

### For OS Detection:
- ✅ Enable "OS Detection" checkbox
- Scan at least a few ports
- Check Console tab for details

### For Network Discovery:
- VMs must be in Bridged mode
- Wait 1-2 minutes for complete scan
- Shows only currently connected devices

### For Troubleshooting:
- Check Console tab for errors
- Try Test Scan first
- Use scanme.nmap.org for testing
- Verify internet connection

---

## ⚠️ IMPORTANT

### Legal Notice:
**Only scan networks you own or have permission to test!**
Unauthorized scanning is illegal.

### Safe Test Targets:
- ✅ `scanme.nmap.org` - Official Nmap test server
- ✅ `localhost` / `127.0.0.1` - Your computer
- ✅ Your home network (with permission)

---

## 🐛 COMMON ISSUES

### "No hosts responded"
- Host may be down or firewalled
- Try TCP Connect scan
- Check internet connection
- Try Test Scan first

### "Invalid target"
- Remove `http://` or `https://`
- Use IP or domain only
- Example: `scanme.nmap.org` not `http://scanme.nmap.org`

### Slow scanning
- Normal for Python-based scanner
- Use T4 timing
- Scan fewer ports
- NetScanner is slower than Nmap (Python vs C)

### VM not showing in discovery
- Set VM network to Bridged mode
- NAT mode hides VM from network

### OS detection not showing
- Only works during port scanning (not network discovery)
- Enable "OS Detection" checkbox
- Scan needs open ports to detect OS
- Some hosts block OS detection

---

## 📊 UNDERSTANDING RESULTS

### Console Tab:
- Real-time progress
- Detailed scan information
- Error messages
- Timing information

### Results Tab:
- Structured tree view
- Host → Ports hierarchy
- Color-coded states:
  - 🟢 Green = Open
  - 🔴 Red = Closed
  - 🟡 Yellow = Filtered

### Status Bar:
- Left: Current status
- Right: Elapsed time
- Progress bar during scan

---

## 🎨 GUI BUTTONS

| Button | Color | Function |
|--------|-------|----------|
| 🔍 START SCAN | Blue | Start port scan |
| 🌐 DISCOVER LOCAL NETWORK | Green | Find devices on subnet |
| 🧪 TEST SCAN | Purple | Test localhost |
| ⏹ STOP SCAN | Red | Stop current scan |

---

## ⌨️ KEYBOARD SHORTCUTS

- **Double-click** device → Set as target
- **Right-click** device → Context menu
- **Ctrl+C** in Console → Copy text

---

## 📁 FILES

- `netscanner_gui.py` - Main GUI application
- `run_gui.bat` - Windows launcher
- `config.yaml` - Configuration file
- `FIXES_APPLIED.md` - Recent fixes documentation
- `GUI_GUIDE.md` - Complete GUI guide

---

## 🆘 NEED HELP?

1. Check Console tab for errors
2. Read `FIXES_APPLIED.md` for recent changes
3. See `GUI_GUIDE.md` for detailed guide
4. Try Test Scan to verify setup
5. Use scanme.nmap.org for testing

---

**Quick Start:** Enter `scanme.nmap.org`, leave ports empty, click START SCAN!
