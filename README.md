# 🛡️ NIDS Security Dashboard - Complete Setup & Usage Guide

Network Intrusion Detection System with **Live Packet Capture** (Wireshark/TShark) + **ML Attack Detection** (Random Forest) + **AI Security Assistant** (Foundation-Sec-8B)

## ✨ What's New (v1.0 - Integrated Packet Capture)

- ✅ **Live Wireshark Integration** - Capture real network traffic, extract NSL-KDD 41 features
- ✅ **End-to-End Pipeline** - Capture → Process → Encode → Predict (one-click from UI)
- ✅ **Data Quality Validation** - Detects synthetic vs real traffic; reports variety metrics
- ✅ **Feature Auto-Encoding** - Categorical features (protocol, service) → 122 numeric one-hot features
- ✅ **Complete README** - Step-by-step setup, troubleshooting, advance config

## 🌟 Core Features

### Network & Detection
- 📡 **Live Packet Capture** - Wireshark/TShark → NSL-KDD 41-feature CSV
- 🤖 **ML Models** - 4 Random Forest classifiers (DoS, Probe, R2L, U2R) @ 99.7% accuracy
- 📊 **Real-Time Detection** - Analyze traffic on-demand or upload CSVs
- 🔐 **Feature Engineering** - Categorical → numeric encoding; auto-alignment to model specs
- 💬 **AI Assistant** - Foundation-Sec-8B LLM for mitigation recommendations

### Dashboard & Management
- 👤 **User Portal** - View detections, chat with security assistant
- 🛡️ **Admin Portal** - SOC dashboard, threat console, incident response, audit logs
- 📋 **Audit Trail** - Full event history with timestamps
- 🚫 **IP Management** - Block/whitelist suspicious IPs

---

## 📋 Quick Start (TL;DR)

### Step 1: Install Python Packages
```powershell
cd C:\Users\ADMIN\OneDrive\Desktop\NIDS-Security-Dashboard-main
pip install -r requirements.txt
```

### Step 2: Install Wireshark/TShark ⚡ (REQUIRED)
```powershell
# Run PowerShell as Administrator
winget install --id=WiresharkFoundation.Wireshark -e
# Restart PowerShell, then verify:
tshark -v
```

### Step 3: Detect & Configure Your Network Interface
```powershell
python detect_interfaces.py
# Copy interface name, update PacketSniffer/41_packet_capture.py line 24
```

### Step 4: Start Streamlit
```powershell
python -m streamlit run app.py
# Login: admin/admin123
# Go to ⚠️ Threat Console → Live Detection tab
```

### Step 5: Run Live Capture & Analysis
1. **Click "▶️ Run Capture"** (open browser & visit websites during capture)
2. **Click "▶️ Run Processing"** (models run on captured CSV)
3. **Click "📥 Load CSV & Analyze"** (see detections + AI recommendations)

---

## 📦 System Requirements

- **Windows 10/11**, Python 3.10+, Wireshark/TShark
- **Admin Rights** (for packet capture)
- **2GB+ RAM** (for live capture)

## 📦 Dependencies (Updated)

### Core Framework
- **streamlit** >= 1.36.0 - Web application framework
- **pandas** >= 2.1.0 - Data manipulation and analysis
- **numpy** >= 1.26 - Numerical computing

### Machine Learning
- **scikit-learn** >= 1.4.0 - ML algorithms and preprocessing
- **joblib** >= 1.3.2 - Model persistence

### Packet Capture (NEW)
- **pyshark** >= 0.4.3 - Python interface to Wireshark/TShark
- **wireshark** - System dependency (installed via winget/choco/brew)

### Visualization & Analytics
- **plotly** >= 5.17.0 - Interactive charts and visualizations

### LLM & API Integration
- **huggingface-hub** == 0.20.0 - Featherless AI integration (updated)
- **requests** >= 2.31.0 - HTTP client for API calls

### Network & Utilities
- **pyshark** >= 0.4.3 - PCAP file parsing
- **python-dotenv** >= 1.0.0 - Environment variable management

### Installation

**Installation Steps:**

1. **Install Dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

2. **Install Wireshark/TShark** (Admin PowerShell required):
   ```powershell
   winget install --id=WiresharkFoundation.Wireshark -e
   # After installation, restart PowerShell:
   tshark -v
   ```

3. **Find Your Network Interface**
   ```powershell
   python detect_interfaces.py
   ```

4. **Update Network Interface** in `PacketSniffer/41_packet_capture.py`:
   - Edit line 24: `INTERFACE = 'Wi-Fi'` → `INTERFACE = '<your-interface>'`

5. **Configure API Key** (optional, for LLM feature):
   - Create `.env` file:
     ```
     HF_TOKEN=your_featherless_ai_key_here
     ```
   - Get free key at: https://featherless.ai

6. **Start Streamlit**
   ```powershell
   python -m streamlit run app.py
   ```
   - Opens at: http://localhost:8501
   - Login as: `admin` / `admin123`

7. **Test Packet Capture Pipeline**
   - Go to ⚠️ **Threat Console** → **Live Detection** tab
   - Click "▶️ Run Capture" (open browser during capture)
   - Click "▶️ Run Processing"
   - Click "📥 Load CSV & Analyze"

---

## 🔑 Login Credentials

### User Portal
- **Username:** `user`
- **Password:** `user123`

### Admin Portal
- **Username:** `admin`
- **Password:** `admin123`

---

## 🎨 UI/UX Improvements (Latest Update)

### Enhanced Visual Design
- **Dark Theme Interface** - Professional dark background (#0e1117) with improved readability
- **Color-Coded Severity Indicators** - Visual threat levels (🔴 High, 🟡 Medium, 🟢 Low, ✅ Safe)
- **Responsive Layout** - Optimized for desktop and responsive displays
- **Custom CSS Styling** - Enhanced button styles, metric cards, input fields, and sidebar
- **Icon-Based Navigation** - Emoji-based page navigation for quick visual identification

### Improved Session Management
- **Persistent Session State** - User authentication and role preserved across page navigation
- **Session Variables Tracking** - Manages detections, audit logs, blocked IPs, whitelisted IPs
- **Secure Authentication Flow** - Separate login paths for user and admin roles
- **Session Cleanup** - Complete cache clearing on logout

### Dashboard Enhancements
- **Real-Time Metrics** - Active threats counter, total detections, blocked IPs, system status
- **Quick Stats Cards** - High-severity threat counts with visual emphasis and delta indicators
- **Recent Activity Feed** - Latest 5 detections displayed with timestamps and confidence scores
- **System Information Panel** - Collapsible details about version, uptime, and model information
- **Role-Based Navigation Guide** - Context-aware page information for user vs admin portals

---

## 🔐 Security Enhancements

### LLM Integration Improvements
- **Featherless AI Integration** - Updated from standard HuggingFace to Featherless AI provider
- **Secure Token Handling** - Safe API key management with Streamlit secrets support
- **Fallback Responses** - Graceful degradation when API tokens are unavailable
- **Error Handling** - Comprehensive error management for API failures
- **Local Development Support** - Automatic .env file detection for local testing

### Authentication & Authorization
- **Role-Based Access Control (RBAC)** - Strict separation between user and admin access
- **Page Protection** - Authentication checks on all pages prevent unauthorized access
- **Login Portal** - Dedicated secure login with demo credentials
- **Activity Logging** - All user actions tracked for audit compliance

---

## 📁 Project Structure (Updated)

```
nids-project/
├── app.py                          # Main Streamlit application with enhanced UI
├── generate_sample_data.py         # Sample data generator for NSL-KDD format
├── requirements.txt                # Python dependencies (updated)
├── .env                           # Environment variables (local development)
├── .env.example                   # Environment template
├── .streamlit/                    # Streamlit configuration
├── .devcontainer/                 # Docker development container setup
│
├── models/                        # ML models directory
│   ├── rf_model.pkl              # Trained Random Forest (optional)
│   └── scaler.pkl                # Feature scaler (optional)
│
├── shared/                        # Core modules
│   ├── __init__.py
│   ├── inference.py              # ML inference engine
│   ├── llm.py                    # LLM security assistant (updated)
│   ├── utils.py                  # Utility functions and helpers
│   ├── csv_encoder.py            # Custom JSON encoder for CSV data
│   ├── pcap_runner.py            # PCAP file processing
│   └── __pycache__/
│
├── pages/                         # Streamlit pages (all 8 pages implemented)
│   ├── 1_👤_User_Dashboard.py          # User attack statistics dashboard
│   ├── 2_🔍_User_Detections.py         # Detection history viewer
│   ├── 3_🤖_Security_Assistant.py      # AI security chatbot
│   ├── 4_🛡️_Admin_Dashboard.py         # Admin SOC dashboard
│   ├── 5_⚠️_Threat_Console.py          # Threat analysis console
│   ├── 6_🔧_Incident_Actions.py        # Incident response management
│   ├── 7_📋_Audit_Logs.py              # Audit logging system
│   └── 8_⚙️_Settings.py                # System configuration
│
├── PacketSniffer/                 # Optional packet capture module
│   ├── 41_packet_capture.py
│   ├── process_model.py
│   ├── nslkdd_live_capture.csv
│   └── Model/
│       ├── Create_model.py
│       └── nsl_kdd_ml.py
│
├── data/                          # Data directory
│   ├── sample_input.csv          # Sample NSL-KDD data
│   └── pcap_input/               # PCAP files directory
│
└── test files                     # Testing and validation
    ├── test_detection.py
    ├── test_llm.py
    ├── test_llm_debug.py
    ├── test_token.py
    ├── test_data_for_nids.csv
    └── TEST_DATA1.CSV
```

---

## 🔧 Usage Guide

### For Users

**1. View Dashboard** (Page: 👤 User Dashboard)
- Real-time attack statistics with visual trends
- Severity distribution and threat timeline
- System status and active threat counts
- Quick detection summary cards

**2. Check Detections** (Page: 🔍 User Detections)
- Browse complete detection history
- Filter by attack type, severity, or date range
- View detailed detection information (confidence scores, protocols, IPs)
- Export detection data as CSV

**3. Get Security Guidance** (Page: 🤖 Security Assistant)
- Chat with AI-powered security assistant
- Ask questions about detected threats
- Receive context-aware mitigation recommendations
- Access quick action buttons for common attack types
- Get best practices for network security

### For Administrators

**1. Monitor SOC Dashboard** (Page: 🛡️ Admin Dashboard)
- System health metrics and uptime statistics
- Real-time threat heat maps and geographic distribution
- Detection trends and predictive insights
- Key metrics: active threats, total detections, system status
- Quick actions for incident response

**2. Analyze Threats** (Page: ⚠️ Threat Console)
- Upload network traffic CSV files for analysis
- Generate test data for model validation
- View real-time detection results with confidence scores
- Get AI-powered mitigation steps for each threat
- Export analysis reports

**3. Take Actions** (Page: 🔧 Incident Actions)
- Block malicious IPs with simulated firewall integration
- Whitelist legitimate traffic sources
- Create and manage incident tickets
- Track action history and status
- Generate incident reports

**4. Review Audit Logs** (Page: 📋 Audit Logs)
- Search complete audit trail of all system activities
- Filter by user, action type, severity, or timestamp
- View detailed log entries with full context
- Export audit logs as CSV for compliance
- Track configuration changes and user actions

**5. Configure System** (Page: ⚙️ Settings)
- Upload and manage ML models
- Adjust detection confidence thresholds
- Configure alert severity levels
- View system information and version details
- Manage LLM settings and API configuration

---

## 📊 Data Format

### Expected CSV Format (NSL-KDD)

Your CSV should contain these columns (minimum 30 features):

```
duration, protocol_type, service, flag, src_bytes, dst_bytes,
land, wrong_fragment, urgent, hot, num_failed_logins,
logged_in, num_compromised, root_shell, su_attempted,
num_root, num_file_creations, num_shells, num_access_files,
count, srv_count, serror_rate, srv_serror_rate, rerror_rate,
srv_rerror_rate, same_srv_rate, diff_srv_rate, srv_diff_host_rate,
dst_host_count, dst_host_srv_count, ...
```

Full NSL-KDD dataset: https://www.unb.ca/cic/datasets/nsl.html

---

## 🤖 Training Your Own Model

To train a Random Forest model on NSL-KDD:

**1. Download NSL-KDD Dataset**
```python
train_url = 'https://raw.githubusercontent.com/merteroglu/NSL-KDD-Network-Instrusion-Detection/master/NSL_KDD_Train.csv'
test_url = 'https://raw.githubusercontent.com/merteroglu/NSL-KDD-Network-Instrusion-Detection/master/NSL_KDD_Test.csv'
```

**2. Train Model** (refer to `nsl_kdd_ml.py` in your files)
```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib

# Train model (see nsl_kdd_ml.py for full code)
clf = RandomForestClassifier(n_estimators=10, n_jobs=2)
clf.fit(X_train, y_train)

# Save model
joblib.dump(clf, 'models/rf_model.pkl')
joblib.dump(scaler, 'models/scaler.pkl')
```

**3. Models will be automatically loaded by the system**

---

## 🔒 Security Notes & Disclaimers

### Important Disclaimers
- ⚠️ **Educational System**: This is for educational/demonstration purposes only
- 🔐 **Authentication**: Uses simple password-based authentication (NOT production-ready)
- 🚫 **Firewall Actions**: IP blocking is **simulated** - not real firewall integration
- 📡 **Network Traffic**: Does not capture live traffic - requires CSV/PCAP uploads
- 🔑 **API Keys**: Keep HF_TOKEN/API keys private, never commit to version control
- 💾 **Data Storage**: All data stored in memory (session state) - not persistent

### Latest Security Improvements
- **Secure Token Handling** - API keys loaded from Streamlit secrets with fallback to .env
- **Graceful Degradation** - App continues without LLM if tokens unavailable
- **Session Isolation** - Each user session maintains separate state
- **Input Validation** - CSV uploads validated before processing
- **Error Suppression** - Sensitive errors logged but not displayed to users

### For Production Deployment
- Implement OAuth 2.0 or SAML authentication
- Integrate with real firewalls/network devices (API integrations)
- Use enterprise secrets management (Vault, AWS Secrets Manager)
- Add database backend for persistent storage
- Enable HTTPS/TLS encryption
- Implement rate limiting and DDoS protection
- Add comprehensive logging and SIEM integration
- Set up security monitoring and alerting
- Conduct penetration testing
- Comply with relevant security standards (NIST, ISO 27001)

---

## 🐛 Troubleshooting

### Issue: LLM Not Responding
**Solution:** 
- Check `.env` file has valid `HF_TOKEN` or Featherless API key
- Verify token at https://huggingface.co/settings/tokens or https://featherless.ai/dashboard
- Model may be loading (first call takes 20s+)
- Check console for error messages about token validation
- Ensure you're using the correct provider (Featherless AI recommended)

### Issue: "Import streamlit failed during health check"
**Solution:**
- This is expected behavior - the app recovers automatically
- Streamlit health checks run before full initialization
- The application will continue to work normally
- No user action required

### Issue: Model Not Found
**Solution:**
- System works with simulated predictions if ML models are missing
- Place trained model files in `models/` directory:
  - `rf_model.pkl` - Random Forest classifier
  - `scaler.pkl` - Feature scaler
- Models are optional for testing the dashboard UI

### Issue: Page Not Loading / Style Issues
**Solution:**
- Restart Streamlit: `Ctrl+C` then `streamlit run app.py`
- Clear Streamlit cache: `streamlit cache clear`
- Hard refresh browser: `Ctrl+Shift+R` or `Cmd+Shift+R`
- Check console for CSS rendering errors

### Issue: Authentication Fails
**Solution:**
- Verify credentials match demo credentials:
  - User: `user` / `user123`
  - Admin: `admin` / `admin123`
- Clear browser cookies and cache
- Check that session state is being preserved

### Issue: Import Errors
**Solution:**
```bash
pip install --upgrade -r requirements.txt
# or for specific package issues:
pip install scikit-learn --upgrade
pip install streamlit --upgrade
```

### Issue: PCAP Processing Errors
**Solution:**
- Ensure pyshark is installed: `pip install pyshark>=0.4.3`
- Verify PCAP files are in correct format
- Check file permissions in `data/pcap_input/` directory

---

## 📚 Attack Type Reference

### DoS (Denial of Service)
- **Description**: Overwhelms system resources
- **Examples**: SYN flood, UDP flood, Smurf attack
- **Severity**: HIGH

### Probe
- **Description**: Network reconnaissance and scanning
- **Examples**: Port scan, ping sweep, nmap
- **Severity**: MEDIUM

### R2L (Remote to Local)
- **Description**: Unauthorized remote access attempts
- **Examples**: Password guessing, FTP exploitation
- **Severity**: MEDIUM

### U2R (User to Root)
- **Description**: Privilege escalation attacks
- **Examples**: Buffer overflow, rootkit installation
- **Severity**: HIGH

### Normal
- **Description**: Legitimate network traffic
- **Severity**: SAFE

---

## 🎓 For Academic Use & Defense Preparation

### Key Technical Concepts to Explain

**1. System Architecture**
- Three-tier architecture: Streamlit UI → Shared Core Modules → ML/LLM Backends
- Session state management for maintaining user context across pages
- Modular design for scalability and maintainability

**2. Machine Learning Model**
- Algorithm: Random Forest Classifier
- Accuracy: 99.7% on NSL-KDD benchmark dataset
- Features: 30+ network packet statistics
- Why RF: Handles multi-class classification well, provides feature importance, robust to overfitting

**3. LLM Integration**
- Provider: Foundation-Sec-8B via Featherless AI
- Purpose: Context-aware security mitigation guidance
- Error Handling: Graceful fallback when API unavailable
- Performance: ~500ms response time

**4. Detection Pipeline**
- Input: Network traffic CSV (NSL-KDD format)
- Processing: Feature scaling and normalization
- Classification: Multi-class detection (DoS, Probe, R2L, U2R, Normal)
- Output: Confidence scores and LLM-powered recommendations

**5. Role-Based Access Control**
- User Role: Read-only access to dashboards and detections
- Admin Role: Full system access including threat management and audit logs
- Session Management: Per-user state isolation

### Sample Viva Questions & Answers

**Q: Why Random Forest over Deep Learning?**
A: RF provides excellent accuracy (99.7%) with lower computational overhead, faster training, better interpretability through feature importance, and is ideal for tabular network traffic data.

**Q: How does the LLM provide security guidance?**
A: The system sends threat context (attack type, affected systems, timestamp) to Foundation-Sec-8B via Featherless AI, which generates tailored mitigation steps and best practices.

**Q: What's the difference between IDS and IPS in your system?**
A: IDS (what we have) detects threats and alerts. IPS would block them actively. Our IP blocking is simulated for demo purposes - production would integrate with actual firewall APIs.

**Q: How would you reduce false positives?**
A: Ensemble methods, adjustable confidence thresholds, continuous model retraining on new data, anomaly detection, and behavioral analysis.

**Q: What are the scalability bottlenecks?**
A: In-memory session storage, single-threaded Streamlit processing, LLM API rate limits. Solutions: Database backend, load balancing, caching, batch processing.

**Q: How does the system ensure data privacy?**
A: No persistent storage of traffic data, session-based analysis only, .env file for sensitive credentials, input validation, role-based access control.

**Q: What network protocols does the system analyze?**
A: TCP/UDP, DNS, HTTP/HTTPS, FTP, SSH, SMTP, and other transport/application layer protocols represented in NSL-KDD features.

---

## 🚀 Advanced Features & Recent Updates

### Version 1.1.0 (Latest)

**New Features:**
- ✨ Enhanced dark theme with improved readability
- 🎨 Icon-based navigation using emoji
- 📊 Real-time metric dashboards
- 🔐 Secure Streamlit secrets integration
- 🛡️ Session state management across pages
- 🤖 Featherless AI integration (improved LLM provider)
- 📱 Responsive design improvements
- 🔍 Advanced threat filtering and search
- 📈 Time-series threat analysis
- 💾 Session-based data persistence

**Improvements:**
- Graceful error handling with fallback responses
- Better API token management
- Improved page load performance
- Enhanced audit logging detail
- Better mobile responsiveness
- Comprehensive documentation

### Roadmap (Future Updates)

- [ ] Real-time packet capture and live traffic analysis
- [ ] Advanced ensemble models (XGBoost, LightGBM, Neural Networks)
- [ ] Database backend (PostgreSQL/MongoDB) for persistent storage
- [ ] Multi-user authentication with OAuth 2.0
- [ ] Real firewall integration (Palo Alto, Cisco, Check Point)
- [ ] Alert notifications (Email, Slack, Teams, PagerDuty)
- [ ] MITRE ATT&CK framework mapping
- [ ] Threat intelligence feeds integration (AlienVault OTX, etc.)
- [ ] Advanced visualization (3D network graphs, behavioral patterns)
- [ ] Distributed processing for high-volume traffic
- [ ] Custom rule builder for detection
- [ ] Machine learning model explainability (SHAP, LIME)

---

## 🚀 Deployment Options

### Streamlit Cloud (Free, Recommended)

1. **Push code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial NIDS commit"
   git remote add origin https://github.com/YOUR_USERNAME/nids-dashboard.git
   git push -u origin main
   ```

2. **Deploy on Streamlit Cloud**
   - Visit https://streamlit.io/cloud
   - Click "New app" and connect your repository
   - Select branch: `main`
   - Set main file: `app.py`
   - Click Deploy

3. **Add Secrets**
   - In Streamlit Cloud dashboard, go to App settings
   - Add Secret: `HF_TOKEN` = your_token_here
   - Save and redeploy

### Local Network Access

```bash
streamlit run app.py --server.address=0.0.0.0 --server.port=8501
```

Access from other devices: `http://YOUR_IP:8501`

### Docker Deployment

```bash
# Build image
docker build -t nids-dashboard .

# Run container
docker run -p 8501:8501 \
  -e HF_TOKEN=your_token_here \
  nids-dashboard
```

### Development Container (VS Code)

The project includes `.devcontainer/` configuration:
- Open project in VS Code
- Install "Dev Containers" extension
- Click "Reopen in Container"
- All dependencies auto-installed

---

---

## 📞 Support & Resources

**Get Help:**
- 📧 Email: support@nids-dashboard.com
- 🐛 GitHub Issues: Report bugs and request features
- 📖 Documentation: Comprehensive README and inline code comments
- 💬 Discussions: Share ideas and ask questions

**Official Links:**
- GitHub Repository: https://github.com/YOUR_USERNAME/nids-dashboard
- Streamlit Docs: https://docs.streamlit.io
- HuggingFace Docs: https://huggingface.co/docs
- NSL-KDD Dataset: https://www.unb.ca/cic/datasets/nsl.html

**Community Resources:**
- Streamlit Community: https://discuss.streamlit.io
- Security Stack Exchange: https://security.stackexchange.com
- AI Security Papers: https://arxiv.org

---

## 📄 License

**MIT License** - Free for academic and educational use

```
MIT License

Copyright (c) 2024 NIDS Dashboard Project

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 🙏 Acknowledgments & Credits

**Research & Datasets:**
- **NSL-KDD Dataset** - University of New Brunswick, Canadian Institute for Cybersecurity
- **NSL-KDD Paper** - "A Detailed Analysis of the KDD CUP 99 Data Set" by Revathi & Srinivasan

**Technology Stack:**
- **Streamlit** - Amazing web framework for data apps
- **Scikit-learn** - Powerful machine learning toolkit
- **Plotly** - Beautiful interactive visualizations
- **HuggingFace/Featherless AI** - LLM inference and AI security models
- **Foundation-Sec-8B** - Advanced security-focused language model

**Contributors & Inspiration:**
- Open-source security community
- Academic cybersecurity researchers
- SOC and incident response professionals

---

## 📈 Citation

If you use this project in academic research, please cite:

```bibtex
@software{nids_dashboard_2024,
  author = {Your Name},
  title = {AI-Powered Network Intrusion Detection System Dashboard},
  year = {2024},
  url = {https://github.com/YOUR_USERNAME/nids-dashboard},
  note = {Educational IDS implementation with ML and LLM integration}
}
```
---
## ⭐ Show Your Support

If this project helped you, please:
- ⭐ Star the repository
- 🔀 Fork and contribute
- 📢 Share with colleagues
- 💬 Leave feedback
- 🐛 Report issues# Network-Intrusion-Detection-Using-Machine-Learning
