# Quick Port Selection Guide

## 🎯 NEW FEATURE: Quick Port Selection Buttons

The GUI now includes quick selection buttons for common port configurations!

---

## How to Use

### Location
Look for the "Quick Select:" buttons below the Ports input field:

```
┌─────────────────────────────────────────────────────────┐
│ 🔌 Ports:                                               │
│ (e.g., 22,80,443 or 1-1000 - leave empty for top 1000) │
│                                                         │
│ ┌─────────────────────────────────────────────────┐   │
│ │                                                   │   │
│ └─────────────────────────────────────────────────┘   │
│                                                         │
│ Quick Select: [Top 10] [Top 30] [Web] [DB] [Clear]    │
└─────────────────────────────────────────────────────────┘
```

### Available Buttons

#### 1. **Top 10** (Fastest - 20 seconds)
**Ports:** `21,22,80,443,3389,8080,3306,445,23,25`

**What it scans:**
- FTP (21)
- SSH (22)
- Telnet (23)
- SMTP (25)
- HTTP (80)
- HTTPS (443)
- SMB (445)
- MySQL (3306)
- RDP (3389)
- HTTP-Alt (8080)

**Use when:** Quick reconnaissance, fast check

---

#### 2. **Top 30** (Balanced - 1-2 minutes) ⭐ RECOMMENDED
**Ports:** `21,22,23,25,53,80,110,135,139,143,443,445,993,995,1433,3306,3389,5432,5900,6379,8080,8443,8888,9090,27017,5000,5001,8000,9000`

**What it scans:**
- File Transfer: FTP, SSH, Telnet
- Email: SMTP, POP3, IMAP (secure & insecure)
- Web: HTTP, HTTPS, alternate ports
- Databases: MySQL, PostgreSQL, MSSQL, MongoDB, Redis
- Remote Access: RDP, VNC, SSH
- Windows: SMB, RPC, NetBIOS
- Development: Node.js, Flask, Django ports

**Use when:** Daily scanning, general reconnaissance, balanced speed/coverage

**Coverage:** ~85% of common services

---

#### 3. **Web** (Fast - 20 seconds)
**Ports:** `80,443,8080,8443,8000,8888,3000,9090`

**What it scans:**
- HTTP (80)
- HTTPS (443)
- HTTP-Alt (8080, 8443)
- Development servers (3000, 8000, 8888)
- Admin panels (9090)

**Use when:** Scanning web servers, looking for web services only

---

#### 4. **DB** (Fast - 20 seconds)
**Ports:** `3306,5432,1433,27017,6379,1521,5984,9042`

**What it scans:**
- MySQL (3306)
- PostgreSQL (5432)
- Microsoft SQL Server (1433)
- MongoDB (27017)
- Redis (6379)
- Oracle (1521)
- CouchDB (5984)
- Cassandra (9042)

**Use when:** Scanning database servers, looking for data stores

---

#### 5. **Clear**
**Action:** Clears the ports field

**Result:** Scanner will use top 1000 ports (default behavior)

**Use when:** You want to reset to default comprehensive scan

---

## Usage Examples

### Example 1: Quick Web Server Check
1. Enter target: `192.168.1.100`
2. Click **[Web]** button
3. Select timing: T5 (Insane)
4. Uncheck all detection
5. Click START SCAN
6. **Result:** Scan completes in 10-15 seconds!

### Example 2: Balanced Daily Scan
1. Enter target: `scanme.nmap.org`
2. Click **[Top 30]** button
3. Select timing: T4 (Aggressive)
4. Keep Service Detection checked
5. Click START SCAN
6. **Result:** Scan completes in 1-2 minutes with good coverage!

### Example 3: Database Server Audit
1. Enter target: `192.168.1.50`
2. Click **[DB]** button
3. Select timing: T4 (Aggressive)
4. Check Service Detection
5. Click START SCAN
6. **Result:** Finds all database services in 20-30 seconds!

### Example 4: Reset to Full Scan
1. Click **[Clear]** button
2. Ports field is now empty
3. Click START SCAN
4. **Result:** Scans top 1000 ports (5-10 minutes)

---

## Visual Guide

```
┌──────────────────────────────────────────────────────────────┐
│                    NetScanner GUI                            │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ⚙️ Scan Configuration                                       │
│                                                              │
│  🎯 Target:                                                  │
│  ┌────────────────────────────────────────────────────┐    │
│  │ 192.168.1.1                                        │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  🔌 Ports:                                                   │
│  ┌────────────────────────────────────────────────────┐    │
│  │ 21,22,23,25,53,80,110,135,139,143,443,445...      │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  Quick Select:                                               │
│  ┌────────┐ ┌────────┐ ┌────┐ ┌────┐ ┌───────┐           │
│  │ Top 10 │ │ Top 30 │ │ Web│ │ DB │ │ Clear │           │
│  └────────┘ └────────┘ └────┘ └────┘ └───────┘           │
│      ↑          ↑         ↑      ↑        ↑                │
│      │          │         │      │        │                │
│   Fastest   Balanced   Web    Database  Reset             │
│   20 sec    1-2 min   only    only    to default          │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## Comparison Table

| Button | Ports | Time (T4) | Coverage | Best For |
|--------|-------|-----------|----------|----------|
| Top 10 | 10 | 20s | ~60% | Quick check |
| Top 30 | 30 | 1-2m | ~85% | Daily use ⭐ |
| Web | 8 | 20s | Web only | Web servers |
| DB | 8 | 20s | DB only | Databases |
| Clear | 1000 | 5-10m | ~95% | Thorough scan |

---

## Tips

### 1. Combine with Timing
- **Top 10 + T5** = Ultra fast (10-15 seconds)
- **Top 30 + T4** = Balanced (1-2 minutes) ⭐
- **Clear + T4** = Thorough (5-10 minutes)

### 2. Combine with Detection
- **Quick buttons + No detection** = Fastest
- **Quick buttons + Service detection** = Balanced
- **Clear + All detection** = Most information

### 3. Custom After Quick Select
- Click a quick button to start
- Then manually edit the ports field
- Add or remove specific ports as needed

### 4. Console Feedback
- When you click a button, console shows: "📌 Quick select: [ports]"
- Helps you see what was selected

---

## Advanced Usage

### Create Your Own Presets

You can manually enter custom port lists and save them for later:

**Example: IoT Devices**
```
80,443,8080,8443,1900,5000,8000,8888,32400
```

**Example: Security Audit**
```
21,22,23,25,80,443,445,3389,8080,1433,3306,5432,27017
```

**Example: Network Infrastructure**
```
22,23,53,80,161,162,443,514,1812,1813
```

Just type them in the Ports field and click START SCAN!

---

## Keyboard Shortcuts

While the buttons are convenient, you can also:
- **Tab** to navigate to Ports field
- **Type** your custom ports
- **Ctrl+A** to select all
- **Ctrl+C** to copy
- **Ctrl+V** to paste

---

## Troubleshooting

### Button doesn't work?
- Make sure GUI is fully loaded
- Check console for error messages
- Try clicking again

### Ports not changing?
- Check if ports field is focused
- Try clicking Clear first, then the button
- Manually clear field and try again

### Want different presets?
- You can edit `netscanner_gui.py`
- Find the `quick_port_configs` list
- Add your own button configurations

---

## Summary

**Quick port selection buttons make scanning faster and easier!**

- **Top 10**: Fastest reconnaissance (20 seconds)
- **Top 30**: Best balance of speed and coverage (1-2 minutes) ⭐
- **Web**: Web servers only (20 seconds)
- **DB**: Databases only (20 seconds)
- **Clear**: Reset to default (top 1000 ports)

**Just click and scan!** No need to remember port numbers anymore! 🎉

---

## See Also

- **TOP_PORTS_REFERENCE.md** - Complete port lists and reference
- **SPEED_OPTIMIZATION_GUIDE.md** - How to make scanning faster
- **QUICK_REFERENCE.md** - General quick reference
- **GUI_GUIDE.md** - Complete GUI guide
