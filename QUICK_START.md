# ⚡ QUICK START - Copy & Paste Commands

## 1️⃣ Install Wireshark (REQUIRED - Admin PowerShell)

```powershell
# Right-click PowerShell > "Run as Administrator"
# Then paste:
winget install --id=WiresharkFoundation.Wireshark -e

# After installation completes, CLOSE and REOPEN PowerShell

# Verify:
tshark -v
```

**Expected**: Shows `TShark (Wireshark) X.X.X`

---

## 2️⃣ Detect Your Network Interface

```powershell
# From project directory:
python detect_interfaces.py
```

**Look for**: Wi-Fi or Ethernet interface in output
**Example**: `\Device\NPF_{ABC123} (Wi-Fi)`
**Copy**: The interface name (e.g., `Wi-Fi`)

---

## 3️⃣ Update Configuration

Edit: `PacketSniffer/41_packet_capture.py`
**Line 24**: Change `INTERFACE = 'Wi-Fi'` to your interface name

---

## 4️⃣ Install Python Packages

```powershell
cd C:\Users\ADMIN\OneDrive\Desktop\NIDS-Security-Dashboard-main
pip install -r requirements.txt
```

---

## 5️⃣ (Optional) Setup LLM

```powershell
# Create .env file in project root with:
HF_TOKEN=your_featherless_ai_key_here
```

Get key free from: https://featherless.ai/dashboard

---

## 6️⃣ Start Dashboard

```powershell
python -m streamlit run app.py
```

Opens: http://localhost:8501
Login: `admin` / `admin123`

---

## 7️⃣ Test Live Capture

1. Go to ⚠️ **Threat Console** → **Live Detection** tab
2. Expand **"▶️ Run Live Capture (local)"**
3. **Click "▶️ Run Capture"** button
   - **While capture runs**: Open browser, visit websites, ping servers
4. **Click "▶️ Run Processing"** button
5. **Click "📥 Load CSV & Analyze"** button
6. See results! 🎉

---

## ✅ Success = All Buttons Work

- ✅ Capture creates CSV file
- ✅ Processing analyzes CSV
- ✅ Analysis shows detection results
- ✅ No "TShark not found" errors

---

## 🆘 Most Common Issues

| Error | Fix |
|-------|-----|
| `TShark not found` | Re-install Wireshark + restart PowerShell |
| CSV empty (0 rows) | Generate more network traffic during capture |
| Permission Denied | Run PowerShell as Administrator |
| No packages found | Run `pip install --upgrade pip` first |

---

## 📁 Key Files

- **Config**: `PacketSniffer/41_packet_capture.py` (line 24 = interface)
- **Output**: `PacketSniffer/nslkdd_live_capture.csv` (auto-created)
- **App**: `app.py` (main Streamlit app)
- **LLM**: `.env` file (optional, for AI recommendations)

---

**Full Guide**: See `WIRESHARK_SETUP.md` or `README.md`

🛡️ Good luck!
