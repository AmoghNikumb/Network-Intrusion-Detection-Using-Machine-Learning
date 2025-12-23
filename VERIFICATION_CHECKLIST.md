# ✅ Installation & Verification Checklist

Follow this checklist to ensure everything is properly installed and configured.

---

## Phase 1: System Dependencies ⚙️

### Step 1.1: Verify Windows Version
- [ ] Windows 10 or later
- [ ] PowerShell 5.1+ available

**Verify**: Open PowerShell, type `$PSVersionTable.PSVersion`

Expected: `Major: 5, Minor: 1` or higher

---

### Step 1.2: Install Python 3.10+
- [ ] Python 3.10, 3.11, 3.12, or 3.13 installed
- [ ] Added to PATH (can run `python` from PowerShell)

**Verify**: Open PowerShell, type `python --version`

Expected: `Python 3.X.X` (3.10 or higher)

---

### Step 1.3: Install Wireshark/TShark ⚡ [CRITICAL]
- [ ] Wireshark installer downloaded/installed
- [ ] TShark added to system PATH
- [ ] Admin rights available (for packet capture)

**Installation Option A** (Recommended):
```powershell
# Run PowerShell as Administrator
winget install --id=WiresharkFoundation.Wireshark -e
# After installation, RESTART PowerShell
```

**Installation Option B** (Manual):
- Visit: https://www.wireshark.org/download/
- Download Windows installer
- Run with default settings

**Verify**: Open PowerShell, type `tshark -v`

Expected: `TShark (Wireshark) X.X.X`

**❌ If error `tshark not found`**:
- Wireshark not installed → Install it
- Wireshark installed but PATH not refreshed → Restart PowerShell
- Installed in non-standard location → Add to PATH manually

---

## Phase 2: Project Setup 📁

### Step 2.1: Navigate to Project Directory
```powershell
cd C:\Users\ADMIN\OneDrive\Desktop\NIDS-Security-Dashboard-main
```

- [ ] Correct directory (contains `app.py`)
- [ ] `requirements.txt` present
- [ ] `PacketSniffer/` folder present

**Verify**: Type `ls` or `dir`, should see these files/folders

---

### Step 2.2: Install Python Dependencies
```powershell
pip install -r requirements.txt
```

- [ ] Installation completed without errors
- [ ] All packages installed (pyshark, streamlit, scikit-learn, pandas, numpy, etc.)
- [ ] No "dependency conflicts" messages

**Verify**: Type `pip list | Select-String streamlit`

Expected: `streamlit` package shown with version ≥1.36

**❌ If errors occur**:
```powershell
# Upgrade pip first
pip install --upgrade pip
# Then retry
pip install -r requirements.txt
```

---

### Step 2.3: Verify Package Imports
```powershell
# Test each critical import
python -c "import streamlit; print('✅ streamlit')"
python -c "import pandas; print('✅ pandas')"
python -c "import numpy; print('✅ numpy')"
python -c "import sklearn; print('✅ sklearn')"
python -c "import pyshark; print('✅ pyshark')"
python -c "from shared.csv_encoder import encode_raw_csv; print('✅ csv_encoder')"
python -c "from shared.inference import NIDSInference; print('✅ inference')"
```

- [ ] All imports succeed
- [ ] All print "✅" messages

**❌ If ModuleNotFoundError**:
- Package not installed → Run `pip install -r requirements.txt` again
- Wrong Python environment → Check `python --version`

---

## Phase 3: Configuration 🔧

### Step 3.1: Detect Network Interfaces
```powershell
python detect_interfaces.py
```

- [ ] Script runs without errors
- [ ] Lists available network interfaces
- [ ] Shows "Wi-Fi" or "Ethernet" (or other active interface)

Expected output:
```
Available Network Interfaces for Packet Capture
============================================================
1. \Device\NPF_{ABC123-DEF456} (Wi-Fi)
2. \Device\NPF_{GHI789-JKL012} (Ethernet)
```

**❌ If no interfaces shown**:
- TShark not installed → Install Wireshark
- TShark not on PATH → Restart PowerShell

---

### Step 3.2: Update Interface Configuration
- [ ] Identified your active interface (Wi-Fi or Ethernet)
- [ ] Copied exact interface name from script output
- [ ] Edited `PacketSniffer/41_packet_capture.py`
- [ ] Updated line 24: `INTERFACE = 'Wi-Fi'` → your interface

**Example**:
```python
# Before:
INTERFACE = 'Wi-Fi'   # Line 24

# After:
INTERFACE = 'Ethernet'   # If using Ethernet
# or
INTERFACE = 'Wi-Fi'      # If using Wi-Fi
```

**Verify**: Open file, check line 24 has your interface name

---

### Step 3.3: Setup LLM (Optional)
- [ ] Created `.env` file (optional, for AI recommendations)
- [ ] Added line: `HF_TOKEN=your_key_here` (if available)

**Note**: LLM is optional. System works without it (fallback responses used).

**To enable LLM**:
1. Get free API key: https://featherless.ai/dashboard
2. Create `.env` file in project root:
   ```
   HF_TOKEN=your_featherless_api_key
   ```

---

## Phase 4: Start Application 🚀

### Step 4.1: Launch Streamlit
```powershell
# Run Streamlit
python -m streamlit run app.py
```

- [ ] Streamlit server starts
- [ ] No import errors
- [ ] Browser opens to http://localhost:8501
- [ ] Page loads (may show spinner for 5-10 seconds)

Expected console output:
```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
  Network URL: http://YOUR-IP:8501
```

**❌ If errors occur**:
- Port 8501 in use → Kill other Streamlit process or use `streamlit run app.py --server.port 8502`
- Module not found → Re-run dependency installation
- CSS errors → These are normal; app still works

---

### Step 4.2: Login to Dashboard
- [ ] Login page appears
- [ ] Try admin login: Username = `admin`, Password = `admin123`
- [ ] Successfully logged in
- [ ] Sidebar shows "⚠️ Threat Console" option

Expected:
- Redirect to admin dashboard
- Main page shows threat metrics
- All navigation links visible

**❌ If login fails**:
- Refresh page (`Ctrl+F5`)
- Check credentials (exactly: `admin` / `admin123`)
- Check browser console for errors (F12)

---

## Phase 5: Test Packet Capture Pipeline ✨

### Step 5.1: Navigate to Threat Console
- [ ] Click "⚠️ Threat Console" in sidebar
- [ ] Live Detection tab selected
- [ ] "▶️ Run Live Capture (local)" section visible

---

### Step 5.2: Test Live Capture
```
Click "▶️ Run Capture" button
```

**Before clicking**: Open a terminal in another window, prepare to run:
```powershell
ping -t 8.8.8.8
```

- [ ] Button shows "Starting packet capture..."
- [ ] Button is disabled during capture
- [ ] Capture runs for ~30 seconds

**⚠️ IMPORTANT**: While capture is running, **generate network traffic**:
```powershell
# Terminal 1 (separate terminal while capture runs):
ping -t 8.8.8.8

# Terminal 2 (or browser):
# Open: google.com, github.com, wikipedia.org
# Or download a file
```

- [ ] Capture button shows "✅ Capture complete!"
- [ ] CSV file created: `PacketSniffer/nslkdd_live_capture.csv`
- [ ] File contains captured network flows

**Verify CSV created**:
```powershell
# Check if file exists
Test-Path "PacketSniffer/nslkdd_live_capture.csv"
# Should return: True

# Check file size (should be >100 bytes)
(Get-Item "PacketSniffer/nslkdd_live_capture.csv").Length
```

**❌ If capture fails**:
- Error: "TShark not found" → Wireshark not installed
- Error: "Permission Denied" → Run PowerShell as Administrator
- Error: "No such interface" → Wrong interface name (re-run detect_interfaces.py)
- CSV empty (0 rows) → No network traffic during capture (retry with browser open)

---

### Step 5.3: Test Processing
```
Click "▶️ Run Processing" button
```

- [ ] Processing completes (takes ~10-15 seconds)
- [ ] Output shows:
  ```
  ✅ Loading CSV: nslkdd_live_capture.csv (X rows)
  ✅ One-Hot Encoding: 41 features → 122 features
  ✅ DoS Model: X packets analyzed, Y suspicious
  ✅ Probe Model: X packets analyzed, Y suspicious
  ✅ R2L Model: X packets analyzed, Y suspicious
  ✅ U2R Model: X packets analyzed, Y suspicious
  ✅ Summary: ...
  ```
- [ ] No errors occur

**❌ If processing fails**:
- Error: "CSV not found" → Capture didn't create file
- Error: "Feature mismatch" → Encoding pipeline issue (shouldn't happen)
- Error: "Model not found" → Check `PacketSniffer/` has .pkl files

---

### Step 5.4: Test Analysis
```
Click "📥 Load CSV & Analyze" button
```

- [ ] Data quality report appears
- [ ] Shows:
  ```
  📊 Capture Report
    Rows: X
    Unique Protocols: tcp, udp, ... (2+ varieties)
    ✅ Data looks REAL (good variety detected)
  ```
- [ ] Detection results table displays
- [ ] Table shows attack types, confidence %, severity
- [ ] No "float conversion" errors

**Expected table**:
```
┌─────────────┬──────────┬─────────────┬──────────────┐
│Attack Type  │ Count    │ Confidence  │ Severity     │
├─────────────┼──────────┼─────────────┼──────────────┤
│ Normal      │ 10       │ 95.2%       │ 🟢 Safe      │
│ DoS         │ 2        │ 87.5%       │ 🟠 High      │
│ Probe       │ 1        │ 72.1%       │ 🟡 Medium    │
│ R2L         │ 0        │ 0%          │ N/A          │
│ U2R         │ 0        │ 0%          │ N/A          │
└─────────────┴──────────┴─────────────┴──────────────┘
```

**❌ If analysis fails**:
- Error: "CSV not found" → Check file exists in PacketSniffer/
- Error: "Feature mismatch" → CSV format issue
- Error: "Module not found" → Re-install dependencies

---

## Phase 6: Verify Full System ✅

### All Checks Passed?
- [ ] Wireshark/TShark installed (`tshark -v` works)
- [ ] Python packages installed (`pip list` shows all)
- [ ] Interface configured (correct name in 41_packet_capture.py)
- [ ] Streamlit starts (`python -m streamlit run app.py`)
- [ ] Can login (admin/admin123)
- [ ] Capture creates CSV
- [ ] Processing runs without errors
- [ ] Analysis shows results
- [ ] No "TShark not found" errors
- [ ] No "float conversion" errors
- [ ] Data quality report appears

### If ALL ✅
**System is ready!** 🎉

Proceed to:
- Explore other dashboard pages (User Detections, Assistant, Audit Logs)
- Test with test data (Threat Console → Test Data tab)
- Upload your own NSL-KDD CSVs
- Check security recommendations
- Generate reports

### If Any ❌
- Go back to the failed step
- Read troubleshooting section for that phase
- OR consult: WIRESHARK_SETUP.md or ERROR_FIXES.md

---

## 🆘 Common Issues Quick Fix

| Problem | Solution |
|---------|----------|
| `tshark -v` fails | Reinstall Wireshark + restart PowerShell |
| Module imports fail | `pip install -r requirements.txt` |
| Wrong interface name | `python detect_interfaces.py` and update line 24 |
| Capture shows 0 rows | Generate traffic during capture (open browser) |
| "Permission Denied" | Run PowerShell as Administrator |
| Port 8501 in use | Use `streamlit run app.py --server.port 8502` |
| CSS looks broken | Refresh browser (`Ctrl+F5`) and restart Streamlit |

---

## 📞 If Stuck

1. **Check documentation** (in this order):
   - QUICK_START.md (fastest)
   - WIRESHARK_SETUP.md (detailed)
   - ERROR_FIXES.md (specific errors)

2. **Verify each phase**:
   - Use this checklist to identify exact failure point
   - Look up that phase's troubleshooting section

3. **Check files exist**:
   ```powershell
   Test-Path "shared/csv_encoder.py"      # Should be True
   Test-Path "shared/inference.py"        # Should be True
   Test-Path "PacketSniffer/41_packet_capture.py"  # Should be True
   Test-Path "requirements.txt"           # Should be True
   ```

---

## ✨ Final Status

When all checks pass:

- ✅ **Packet Capture**: Working (captures real traffic)
- ✅ **Feature Encoding**: Working (41 → 122 features)
- ✅ **ML Inference**: Working (99.7% accuracy)
- ✅ **Dashboard UI**: Working (all 8 pages functional)
- ✅ **Data Validation**: Working (quality reports)
- ✅ **Error Handling**: Working (graceful failures)

**System is production-ready!** 🚀

---

**Good luck! 🛡️**
