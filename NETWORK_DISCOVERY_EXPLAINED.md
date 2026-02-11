# Network Discovery - Active Devices Only

## 🎯 Important: Only Shows CURRENTLY ACTIVE Devices

---

## How It Works

### What Network Discovery Does:

✅ **Shows ONLY devices that are ACTIVE RIGHT NOW**
- Devices must be powered on
- Devices must be connected to the network
- Devices must respond to network probes

❌ **Does NOT show:**
- Devices that were connected in the past
- Saved devices in router memory
- Devices that are powered off
- Devices that are sleeping/hibernating
- Historical connection records

---

## Technical Details

### Detection Methods:

The scanner uses multiple methods to verify a device is CURRENTLY ACTIVE:

#### 1. Port Scanning (Primary Method)
```
Tries to connect to common ports:
- 80 (HTTP)
- 443 (HTTPS)
- 22 (SSH)
- 445 (SMB)
- 139 (NetBIOS)
- 3389 (RDP)
- 8080 (HTTP-Alt)
- 21 (FTP)
- 23 (Telnet)
- 25 (SMTP)

If ANY port responds → Device is ACTIVE
If NO ports respond → Device is NOT active (not shown)
```

#### 2. ICMP Ping (Secondary Method)
```
Sends ping packet to device
If ping responds → Device is ACTIVE
If no response → Device is NOT active (not shown)
```

#### 3. Timeout Settings
```
Connection timeout: 0.3 seconds
Ping timeout: 1 second

Short timeouts ensure we only detect devices that respond IMMEDIATELY
= Device is CURRENTLY ACTIVE
```

---

## Why You Might Not See Some Devices

### 1. Device is Powered Off
**Problem:** Device is not running
**Solution:** Turn on the device and scan again

### 2. Device is Sleeping/Hibernating
**Problem:** Device is in low-power mode
**Solution:** Wake up the device and scan again

### 3. Firewall Blocking
**Problem:** Device firewall blocks all incoming connections
**Solution:** 
- Temporarily disable firewall on target device
- Or enable specific ports (80, 443, 22, etc.)

### 4. VM in NAT Mode
**Problem:** Virtual machines in NAT mode are on a different network
**Solution:** Change VM network adapter to "Bridged" mode

### 5. Different Subnet
**Problem:** Device is on a different network segment
**Solution:** 
- Scanner only checks your local subnet (e.g., 192.168.1.0/24)
- If device is on 192.168.2.x, it won't be found
- Manually scan the device by IP address

### 6. Wireless Isolation Enabled
**Problem:** Router has "AP Isolation" or "Client Isolation" enabled
**Solution:** Disable wireless isolation in router settings

### 7. Device Has No Open Ports
**Problem:** Device has all ports closed and doesn't respond to ping
**Solution:** This is rare, but some security-hardened devices might not respond

---

## Comparison: Router vs NetScanner

### Router's Device List:
```
Shows: All devices that EVER connected
Includes:
- Currently connected devices ✓
- Previously connected devices ✓
- Saved/remembered devices ✓
- Devices that haven't connected in days/weeks ✓

Example:
- Your phone (connected now) ✓
- Friend's phone (visited last week) ✓
- Old laptop (not used in months) ✓
```

### NetScanner Discovery:
```
Shows: ONLY devices CURRENTLY ACTIVE
Includes:
- Currently connected devices ✓
- Previously connected devices ✗
- Saved/remembered devices ✗
- Offline devices ✗

Example:
- Your phone (connected now) ✓
- Friend's phone (visited last week) ✗
- Old laptop (not used in months) ✗
```

---

## Real-World Example

### Scenario: Home Network

**Router shows:**
1. 192.168.1.1 - Router (active)
2. 192.168.1.10 - Desktop PC (active)
3. 192.168.1.15 - Laptop (offline - last seen yesterday)
4. 192.168.1.20 - Phone (active)
5. 192.168.1.25 - Tablet (offline - last seen last week)
6. 192.168.1.30 - Smart TV (active)
7. 192.168.1.35 - Guest phone (offline - visited 2 weeks ago)
8. 192.168.1.40 - Old printer (offline - not used in months)

**NetScanner shows:**
1. 192.168.1.1 - Router (active) ✓
2. 192.168.1.10 - Desktop PC (active) ✓
3. 192.168.1.20 - Phone (active) ✓
4. 192.168.1.30 - Smart TV (active) ✓

**Result:** Only 4 devices shown (the ones that are CURRENTLY ACTIVE)

---

## How to Verify a Device is Active

### Method 1: Check Device Status
- Is the device powered on?
- Is the device connected to WiFi/Ethernet?
- Can you use the device normally?

### Method 2: Ping Test
```bash
# Windows
ping 192.168.1.10

# If you get replies, device is active
# If you get "Request timed out", device is not active
```

### Method 3: Check Router
- Log into your router
- Look at "Connected Devices" or "DHCP Clients"
- See which devices are currently connected

---

## Troubleshooting

### "I know my device is on, but it's not showing"

**Check these:**

1. **Same network?**
   - Is device on same WiFi network?
   - Is device on same subnet?

2. **Firewall?**
   - Try disabling firewall temporarily
   - Or allow incoming connections on common ports

3. **VM?**
   - Change network adapter to Bridged mode
   - Restart VM

4. **Wireless isolation?**
   - Check router settings
   - Disable AP/Client isolation

5. **IP address?**
   - Check device's IP address
   - Make sure it's in the same subnet (e.g., 192.168.1.x)

### "Discovery found fewer devices than my router shows"

**This is NORMAL and EXPECTED!**

Router shows:
- All devices (current + historical)

NetScanner shows:
- Only CURRENTLY ACTIVE devices

If router shows 10 devices but NetScanner finds 4:
- 4 devices are currently active ✓
- 6 devices are offline/historical ✗

---

## Best Practices

### 1. Run Discovery When Devices Are On
- Make sure devices you want to find are powered on
- Wake up sleeping devices
- Connect to WiFi if disconnected

### 2. Disable Firewalls Temporarily
- For better detection, temporarily disable firewalls
- Remember to re-enable after scanning

### 3. Use Bridged Mode for VMs
- If scanning VMs, use Bridged network mode
- NAT mode puts VMs on different network

### 4. Check Subnet
- Scanner checks your local subnet only
- If device is on different subnet, scan manually by IP

### 5. Wait for Full Scan
- Discovery takes 1-2 minutes
- Don't stop it early
- Let it check all 254 IP addresses

---

## Technical Implementation

### Code Flow:

```python
1. Detect your IP address (e.g., 192.168.1.5)
2. Calculate subnet (e.g., 192.168.1.0/24)
3. Generate list of IPs to check (192.168.1.1 - 192.168.1.254)
4. For each IP:
   a. Try to connect to common ports (timeout: 0.3s)
   b. If any port responds → Device is ACTIVE
   c. Try ICMP ping (timeout: 1s)
   d. If ping responds → Device is ACTIVE
   e. If nothing responds → Device is NOT active (skip)
5. Collect all ACTIVE devices
6. Try to resolve hostnames
7. Display results
```

### Why This Ensures Only Active Devices:

1. **Short timeouts (0.3s)** - Only devices responding IMMEDIATELY are detected
2. **Active connection attempts** - Must establish actual connection, not just DNS lookup
3. **Multiple verification methods** - Port scan + ping ensures device is truly active
4. **No caching** - Fresh scan every time, no historical data
5. **Real-time responses** - Device must respond during the scan

---

## Summary

**Network Discovery shows ONLY devices that are:**
- ✅ Powered on RIGHT NOW
- ✅ Connected to network RIGHT NOW
- ✅ Responding to network probes RIGHT NOW

**It does NOT show:**
- ❌ Devices that were connected in the past
- ❌ Saved devices in router memory
- ❌ Offline devices
- ❌ Historical connection records

**This is by design to give you an accurate, real-time view of your network!**

---

## FAQ

**Q: Why does my router show more devices?**
A: Router shows historical data. NetScanner shows only current devices.

**Q: Can I see historical devices?**
A: No, NetScanner only shows currently active devices. Check your router for history.

**Q: My VM doesn't show up?**
A: Change VM network to Bridged mode. NAT mode hides VMs.

**Q: Device is on but not showing?**
A: Check firewall, wireless isolation, and subnet. Try manual scan by IP.

**Q: How often should I run discovery?**
A: Run it whenever you want to see what's currently connected. Results are real-time.

**Q: Is this more accurate than router?**
A: For CURRENT devices, yes! Router shows historical data too.

---

**Bottom line: If a device shows up in NetScanner discovery, it's ACTIVE RIGHT NOW!** ✅
