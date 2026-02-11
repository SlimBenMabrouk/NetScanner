# Device Identification Guide

## 🔍 Enhanced Device Identification

NetScanner now uses multiple methods to identify unknown devices on your network!

---

## Identification Methods

### Method 1: Reverse DNS Lookup (Primary)
```
Queries DNS server for hostname
Example: 192.168.1.10 → "Johns-Laptop"

Also analyzes hostname for device type:
- "android", "iphone" → Mobile Phone
- "laptop", "notebook" → Laptop
- "desktop", "pc" → Desktop PC
- "router", "gateway" → Router/Gateway
- "printer" → Printer
- "tv", "smart" → Smart TV
- "nas", "storage" → NAS/Storage
- "camera", "cam" → Camera
```

### Method 2: NetBIOS Name Resolution (Windows)
```
Uses Windows NetBIOS protocol
Command: nbtstat -A <IP>

Identifies Windows devices by their NetBIOS name
Example: 192.168.1.10 → "DESKTOP-ABC123"
```

### Method 3: MAC Address Vendor Lookup
```
Gets MAC address from ARP cache
Identifies device by manufacturer

Common Vendors:
- 00:50:56, 00:0C:29 → VMware VM
- 08:00:27, 0A:00:27 → VirtualBox VM
- 00:15:5D, 00:1D:D8 → Hyper-V VM
- DC:A6:32, B8:27:EB → Raspberry Pi
- 00:1B:63, 00:24:E4 → Apple Device
- 00:50:F2, 00:E0:4C → Router/AP
```

### Method 4: Port-Based Identification
```
Checks which ports are open to guess device type

Port → Device Type:
- 80, 443, 8080 → Web Server
- 22 → Linux/Unix Server
- 3389, 445, 139 → Windows PC
- 631, 9100 → Printer
- 5900 → VNC Server
- 3306, 5432 → Database Server
```

### Method 5: Fallback Naming
```
If all methods fail, creates descriptive name:
- Device-33 (for 192.168.1.33)
- Device-51 (for 192.168.1.51)
- Device-28 (for 192.168.1.28)
```

---

## What You'll See

### Before (Old Version):
```
Found: 192.168.1.1 (maxbox5g.home)
Found: 192.168.1.33 (Unknown)
Found: 192.168.1.51 (Unknown)
Found: 192.168.1.28 (Unknown)
```

### After (New Version):
```
Found: 192.168.1.1 (maxbox5g.home) - Router/Gateway
Found: 192.168.1.33 (Windows-PC-33) - Windows PC
Found: 192.168.1.51 (RaspberryPi-51) - Raspberry Pi
Found: 192.168.1.28 (Apple-28) - Apple Device
```

---

## Device Types Detected

### Computers:
- Desktop PC
- Laptop
- Windows PC
- Linux/Unix Server
- Workstation

### Mobile Devices:
- Mobile Phone
- Tablet
- Apple Device

### Network Equipment:
- Router/Gateway
- Access Point
- Switch
- Modem

### Servers:
- Web Server
- Database Server
- File Server
- NAS/Storage

### IoT & Smart Devices:
- Smart TV
- Camera
- Printer
- IoT Device
- Smart Home Device

### Virtual Machines:
- VMware VM
- VirtualBox VM
- Hyper-V VM

### Development Boards:
- Raspberry Pi
- Arduino
- Development Board

---

## Examples

### Example 1: Home Network
```
192.168.1.1   - Router (TP-Link-Router) - Router/Gateway
192.168.1.10  - Desktop-PC - Windows PC
192.168.1.15  - Johns-iPhone - Mobile Phone
192.168.1.20  - Samsung-TV - Smart TV
192.168.1.25  - HP-Printer - Printer
192.168.1.30  - RaspberryPi-30 - Raspberry Pi
```

### Example 2: Office Network
```
192.168.1.1   - Gateway - Router/Gateway
192.168.1.10  - Server-01 - Linux/Unix Server
192.168.1.20  - Workstation-20 - Desktop PC
192.168.1.30  - Laptop-30 - Laptop
192.168.1.40  - NAS-Storage - NAS/Storage
192.168.1.50  - Printer-50 - Printer
```

### Example 3: Lab Network
```
192.168.1.1   - Router - Router/Gateway
192.168.1.10  - VMware-10 - VMware VM
192.168.1.20  - VirtualBox-20 - VirtualBox VM
192.168.1.30  - RaspberryPi-30 - Raspberry Pi
192.168.1.40  - Web-Server-40 - Web Server
```

---

## How to Get Better Identification

### 1. Set Hostnames on Devices
```
Windows:
- Settings → System → About → Rename this PC

Linux:
- sudo hostnamectl set-hostname my-device-name

Router:
- Log into router admin panel
- Set device name/hostname
```

### 2. Enable NetBIOS (Windows)
```
Control Panel → Network and Sharing Center
→ Change adapter settings
→ Right-click adapter → Properties
→ Internet Protocol Version 4 (TCP/IPv4) → Properties
→ Advanced → WINS tab
→ Enable NetBIOS over TCP/IP
```

### 3. Assign Static IPs with Names
```
In your router:
- DHCP Reservation
- Assign static IP to device
- Set friendly name
```

### 4. Use mDNS/Bonjour (Apple)
```
macOS/iOS devices automatically broadcast names
Example: Johns-MacBook.local
```

---

## Troubleshooting

### "Still shows Unknown"

**Possible reasons:**

1. **Device has no hostname set**
   - Set hostname on the device
   - Or assign name in router

2. **Firewall blocking NetBIOS**
   - Temporarily disable firewall
   - Or allow NetBIOS ports (137-139)

3. **Device doesn't respond to queries**
   - Some devices are very locked down
   - Try port-based identification

4. **MAC vendor not in database**
   - Less common manufacturers
   - Will use port-based identification

### "Wrong device type detected"

**This can happen because:**

1. **Multiple ports open**
   - Device has web server + other services
   - First detected port determines type

2. **Generic hostname**
   - Hostname doesn't indicate device type
   - Try setting more descriptive hostname

3. **Unknown MAC vendor**
   - Manufacturer not in database
   - Falls back to port-based detection

---

## Technical Details

### Identification Priority:

```
1. Reverse DNS + Hostname Analysis (most reliable)
   ↓
2. NetBIOS Name (Windows devices)
   ↓
3. MAC Address Vendor (hardware-based)
   ↓
4. Open Port Analysis (service-based)
   ↓
5. Fallback Naming (IP-based)
```

### Timeouts:

```
- DNS lookup: 2 seconds
- NetBIOS query: 2 seconds
- ARP lookup: 1 second
- Port check: 0.2 seconds per port
```

### Performance:

```
- Identification adds ~1-2 seconds per device
- Runs in parallel with discovery
- Minimal impact on scan time
```

---

## Privacy & Security

### What Information is Collected:

- ✅ IP address (local network only)
- ✅ Hostname (if available)
- ✅ MAC address (from local ARP cache)
- ✅ Open ports (for identification)

### What is NOT Collected:

- ❌ Personal data
- ❌ Browsing history
- ❌ Files or documents
- ❌ Passwords or credentials
- ❌ Network traffic content

### Data Storage:

- All data stays on your computer
- Nothing sent to external servers
- Data cleared when scan completes
- No persistent storage

---

## Best Practices

### 1. Name Your Devices
```
Give devices descriptive hostnames:
- "Johns-Laptop" instead of "DESKTOP-ABC123"
- "Living-Room-TV" instead of "Samsung-TV"
- "Office-Printer" instead of "HP-12345"
```

### 2. Use Consistent Naming
```
Pattern: [Location]-[Type]-[Owner]
Examples:
- Bedroom-Laptop-John
- Kitchen-Tablet-Mary
- Office-Desktop-Work
```

### 3. Document Your Network
```
Keep a list of devices:
- IP address
- Hostname
- Device type
- Owner/Purpose
- MAC address
```

### 4. Regular Scans
```
Run discovery regularly to:
- Find new devices
- Detect unauthorized devices
- Update device information
- Verify network security
```

---

## Summary

**NetScanner now uses 5 methods to identify devices:**

1. ✅ Reverse DNS + Hostname Analysis
2. ✅ NetBIOS Name Resolution (Windows)
3. ✅ MAC Address Vendor Lookup
4. ✅ Port-Based Identification
5. ✅ Fallback Naming

**Result:** Much better identification of "Unknown" devices!

**Your devices will now show:**
- Descriptive names (not just "Unknown")
- Device types (PC, Phone, Printer, etc.)
- Better organization in results

**Try it now:** Run "Discover Active Devices" and see the improved identification! 🎉

---

## See Also

- **NETWORK_DISCOVERY_EXPLAINED.md** - How discovery works
- **ACTIVE_DEVICES_ONLY.txt** - Active devices explanation
- **QUICK_REFERENCE.md** - General quick reference
