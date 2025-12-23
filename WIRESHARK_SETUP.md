# 🛡️ NIDS Dashboard - Wireshark Integration Setup Instructions

## ⚡ CRITICAL FIRST STEP: Install Wireshark/TShark

This is **REQUIRED** for the packet capture feature to work. Without it, the "Run Capture" button will fail with `TSharkNotFoundException`.

### Installation Options

#### **Option 1: Winget (Fastest - Recommended for Windows 10/11)**

1. **Open PowerShell as Administrator**
   - Press `Win + X` → Select "Windows PowerShell (Admin)"

2. **Run Installation Command**
   ```powershell
   winget install --id=WiresharkFoundation.Wireshark -e
   ```

3. **Wait for installation to complete** (~5-10 minutes)

4. **Close PowerShell completely**

5. **Reopen PowerShell** (to refresh PATH environment)

6. **Verify Installation**
   ```powershell
   tshark -v
   ```
   Should show version info like: `TShark (Wireshark) 4.0.0`

---

#### **Option 2: Direct Download (Windows)**

1. Visit: https://www.wireshark.org/download/
2. Download "Windows Installer (64-bit)"
3. Run installer with default settings
4. When prompted "Install Npcap", click "Install Npcap X.XX"
5. Restart computer after installation
6. Verify: Open PowerShell and run `tshark -v`

---

#### **Option 3: Chocolatey (Windows)**

If you have Chocolatey installed:

```powershell
# Run PowerShell as Administrator
choco install wireshark -y
```

Then restart PowerShell and verify: `tshark -v`

---

## Step 2: Identify Your Network Interface

After TShark is installed:

```powershell
python detect_interfaces.py
```

**Example Output:**
```
Available Network Interfaces for Packet Capture
============================================================
1. \Device\NPF_{ABC123-DEF456} (Wi-Fi)
2. \Device\NPF_{GHI789-JKL012} (Ethernet)
3. \Device\NPF_{MNO345-PQR678} (Local Area Connection)

✅ Copy the interface number or name (e.g., 'Wi-Fi' or 'Ethernet')
   Then update: PacketSniffer/41_packet_capture.py
   Change:     INTERFACE = 'Wi-Fi'  →  INTERFACE = '<your-interface>'
```

**Find the interface that matches YOUR network:**
- If using **Wi-Fi**: Look for "Wi-Fi" entry
- If using **Ethernet**: Look for "Ethernet" entry
- If using **VPN**: May show as "Cisco AnyConnect" or similar

---

## Step 3: Update PacketSniffer Configuration

Edit file: `PacketSniffer/41_packet_capture.py`

**Find line 24:**
```python
INTERFACE = 'Wi-Fi'   # ← Update this line
```

**Replace with your interface name from Step 2:**
```python
INTERFACE = 'Ethernet'   # If using Ethernet
# OR
INTERFACE = 'Wi-Fi'      # If using Wi-Fi
```

Save the file.

---

## Step 4: Install Python Dependencies

```powershell
cd C:\Users\ADMIN\OneDrive\Desktop\NIDS-Security-Dashboard-main

pip install -r requirements.txt
```

**Expected Output:** Should install packages including pyshark, streamlit, scikit-learn, pandas, etc.

---

## Step 5: Configure LLM (Optional)

If you want AI-powered security recommendations:

1. Get free API key from: https://featherless.ai/dashboard
2. Create `.env` file in project root:
   ```
   HF_TOKEN=your_featherless_ai_key_here
   ```

If you skip this, the system will use hardcoded fallback recommendations (still functional).

---

## Step 6: Start Streamlit Application

```powershell
# Navigate to project (if not already there)
cd C:\Users\ADMIN\OneDrive\Desktop\NIDS-Security-Dashboard-main

# Run Streamlit
python -m streamlit run app.py
```

**Expected Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://<YOUR-IP>:8501
```

**Browser opens automatically** to http://localhost:8501

---

## Step 7: Test the Complete Packet Capture Pipeline

### A. Login to Dashboard

1. Click **"admin"** option
2. Enter credentials:
   - Username: `admin`
   - Password: `admin123`
3. Click "🛡️ Threat Console" in sidebar

---

### B. Navigate to Live Detection

1. Click the **"Live Detection"** tab
2. Expand the **"▶️ Run Live Capture (local)"** section

---

### C. Run the Capture Pipeline

#### **Step 1: Click "▶️ Run Capture" Button**

- A message appears: "Starting packet capture..."
- Button is disabled during capture

**⚠️ IMPORTANT: While capture is running (takes ~30 seconds):**

Open a terminal or browser and **generate network traffic**:

```powershell
# Option 1: Ping a server (in separate terminal)
ping -t 8.8.8.8

# Option 2: Open browser and visit multiple websites
# - google.com
# - github.com
# - wikipedia.org
# - Download a file

# Option 3: Use curl to generate traffic
curl https://www.google.com
```

- Capture waits for ~50 packets or 30 seconds of activity
- More traffic = better detection accuracy

#### **Step 2: Wait for Capture Complete**

Button shows: **"✅ Capture complete!"**

Expected output on screen:
```
Capture Output:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Capture started on interface: Wi-Fi
⏳ Capturing 50 packets...
✅ Captured 50 packets in 25.3 seconds
✅ Extracted 15 network flows
✅ Saved to: nslkdd_live_capture.csv (15 rows)
```

**File created**: `PacketSniffer/nslkdd_live_capture.csv` (15 rows + 1 header = 16 lines)

---

#### **Step 3: Click "▶️ Run Processing" Button**

- Runs the ML models on the captured CSV
- Takes ~10-15 seconds

Expected output:
```
Processing Output:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Loading CSV: nslkdd_live_capture.csv (15 rows)
✅ One-Hot Encoding: 41 features → 122 features
✅ DoS Model: 5 packets analyzed, 0 suspicious (0.0%)
✅ Probe Model: 5 packets analyzed, 0 suspicious (0.0%)
✅ R2L Model: 5 packets analyzed, 0 suspicious (0.0%)
✅ U2R Model: 5 packets analyzed, 0 suspicious (0.0%)
✅ Summary: Normal traffic detected (0 threats)
```

---

#### **Step 4: Click "📥 Load CSV & Analyze" Button**

- Loads the captured CSV
- Shows data quality report
- Runs ML model inference
- Displays results

Expected output:

```
📊 Capture Report
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Rows: 15
  Unique Protocols: tcp, udp (2 varieties)
  Protocol Distribution: TCP 60%, UDP 40%
  Unique Services: http, ssh, dns (3 unique)
  Byte Values: min=0, max=1500, avg=450
  Duration Values: min=0.5, max=30, avg=8.2
  
✅ Data looks REAL (good variety detected)
  - Multiple protocols observed
  - Varied byte values
  - Realistic duration distribution
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Detection Results:
┌─────────────┬──────────┬─────────────┬──────────────┐
│Attack Type  │ Count    │ Confidence  │ Severity     │
├─────────────┼──────────┼─────────────┼──────────────┤
│ Normal      │ 15       │ 98.5%       │ 🟢 Safe      │
│ DoS         │ 0        │ 0%          │ N/A          │
│ Probe       │ 0        │ 0%          │ N/A          │
│ R2L         │ 0        │ 0%          │ N/A          │
│ U2R         │ 0        │ 0%          │ N/A          │
└─────────────┴──────────┴─────────────┴──────────────┘
```

---

## ✅ Success Indicators

You'll know everything is working when:

1. ✅ `tshark -v` shows TShark version
2. ✅ Capture button captures packets and creates CSV
3. ✅ Processing button analyzes CSV without errors
4. ✅ Analysis tab shows detection results
5. ✅ No "TShark not found" error appears
6. ✅ Detection table displays captured flows

---

## 🔧 Troubleshooting

### Problem 1: `tshark -v` shows "command not found"

**Solution:**
- Run PowerShell as Administrator again
- Re-run installation: `winget install --id=WiresharkFoundation.Wireshark -e`
- **IMPORTANT**: Restart computer after installation
- Verify again: `tshark -v`

---

### Problem 2: Capture runs but CSV is empty (0 rows)

**Possible Causes:**
1. **No network traffic during capture** - No websites opened, no pings sent
2. **Wrong interface selected** - Capturing from dummy/inactive interface
3. **Firewall blocking traffic** - VPN or firewall filtering packets

**Solutions:**
1. **Generate more traffic**: While capture runs, open 5+ websites, download a file, run continuous ping
2. **Verify interface**: Run `python detect_interfaces.py` again; check Wi-Fi is active
3. **Try another interface**: Update INTERFACE to Ethernet if Wi-Fi fails
4. **Increase capture duration**: Edit `PACKET_LIMIT = 50` → `PACKET_LIMIT = 200` in 41_packet_capture.py

---

### Problem 3: Error: "Permission Denied" or access violations

**Solution:**
```powershell
# Run PowerShell as Administrator
# Right-click PowerShell → "Run as Administrator"
# Then try capture again
```

Packet capture requires admin privileges on Windows.

---

### Problem 4: Dashboard shows "Data looks synthetic (low variety)"

**Meaning**: Capture succeeded but detected minimal network activity (likely localhost only)

**Solutions:**
1. Ensure your network interface is active (Wi-Fi connected or Ethernet plugged in)
2. During capture, **actively use** the network:
   ```powershell
   # Terminal 1: Run capture
   # Terminal 2: While capture runs...
   ping -t google.com
   ```
3. Open browser to multiple websites simultaneously
4. Download a large file (generates more traffic)

---

### Problem 5: "Processing failed - feature mismatch"

**Solution:**
This error means the CSV encoding pipeline encountered categorical columns it couldn't handle.

- Update `shared/csv_encoder.py` if your CSV has extra columns
- Or use standard NSL-KDD format (41 columns)

---

## 📝 File Locations & Outputs

- **Captured CSV**: `PacketSniffer/nslkdd_live_capture.csv` (created by capture script)
- **Config file**: `PacketSniffer/41_packet_capture.py` (edit line 24 for interface)
- **ML Models**: `PacketSniffer/clf_DoS.pkl`, `clf_Probe.pkl`, `clf_R2L.pkl`, `clf_U2R.pkl`
- **Scalers**: `PacketSniffer/scaler_DoS.pkl`, `scaler_Probe.pkl`, `scaler_R2L.pkl`, `scaler_U2R.pkl`
- **LLM Config**: `.env` (optional; set HF_TOKEN)

---

## 🚀 Next Steps After Successful Capture

1. **Explore Detected Threats**: Check "2_🔍_User_Detections" page
2. **View Audit Logs**: Check "7_📋_Audit_Logs" for history
3. **Try Admin Actions**: Block IPs in "6_🔧_Incident_Actions"
4. **Get AI Guidance**: Ask security assistant in "3_🤖_Security_Assistant"
5. **Generate Test Data**: Use "Test Data" tab to simulate attacks
6. **Test with Real Attacks** (simulation): Upload malicious traffic CSV

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| Install Wireshark | `winget install --id=WiresharkFoundation.Wireshark -e` |
| Verify TShark | `tshark -v` |
| List interfaces | `python detect_interfaces.py` |
| Start Streamlit | `python -m streamlit run app.py` |
| Install dependencies | `pip install -r requirements.txt` |
| Clear Streamlit cache | `streamlit cache clear` |
| Run tests | `python -m pytest` |

---

## 📚 Full Documentation

For complete documentation, see: `README.md` in the project root

---

**Status**: ✅ Ready to Use After Wireshark Installation

Good luck with the NIDS Dashboard! 🛡️
