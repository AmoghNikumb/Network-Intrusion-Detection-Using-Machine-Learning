# NSL-KDD Network Intrusion Detection System

A real-time network intrusion detection system that captures live network traffic, extracts NSL-KDD features, and uses machine learning models to detect various types of network attacks.

## Overview

This system consists of two main components:

1. **Traffic Capture & Feature Extraction** (`41_packet_capture.py`) - Captures live network packets and extracts the 41 standard NSL-KDD features
2. **Attack Detection** (`process_model.py`) - Analyzes captured data using pre-trained ML models to detect four attack categories: DoS, Probe, R2L, and U2R

## Features

- **Real-time packet capture** using PyShark/Wireshark
- **NSL-KDD feature extraction** including:
  - Basic connection features (duration, protocol, service, etc.)
  - Content features (failed logins, root access attempts, etc.)
  - Traffic features (count, connection rates, error rates)
  - Host-based features (destination host statistics)
- **Multi-model detection** for different attack types
- **Flow-based analysis** with configurable timeout windows
- **Automatic feature alignment** to match trained models

## Requirements

### System Dependencies
- Python 3.7+
- Wireshark (required by PyShark)

### Python Packages
```bash
pip install pyshark pandas numpy joblib scikit-learn
```

### Pre-trained Models
The system requires four pre-trained classifier files:
- `clf_DoS.pkl` - Denial of Service detection model
- `clf_Probe.pkl` - Probing/scanning detection model
- `clf_R2L.pkl` - Remote-to-Local attack detection model
- `clf_U2R.pkl` - User-to-Root attack detection model

And their corresponding scalers:
- `scaler_DoS.pkl`
- `scaler_Probe.pkl`
- `scaler_R2L.pkl`
- `scaler_U2R.pkl`

## Installation

1. **Install Wireshark**:
   - Windows: Download from [Wireshark.org](https://www.wireshark.org/)
   - Linux: `sudo apt-get install wireshark`
   - macOS: `brew install wireshark`

2. **Install Python dependencies**:
   ```bash
   pip install pyshark pandas numpy joblib scikit-learn
   ```

3. **Place model files** in the same directory as the scripts

## Configuration

### Traffic Capture Settings (`41_packet_capture.py`)

```python
INTERFACE = 'Wi-Fi'        # Your network interface name
PACKET_LIMIT = 500         # Number of packets to capture (None for unlimited)
FLOW_TIMEOUT = 60.0        # Seconds before flushing idle flows
HOST_WINDOW = 60.0         # Time window for host-level statistics
OUTPUT_CSV = "nslkdd_live_capture.csv"
```

**Finding your interface name**:
- Windows: Use "Wi-Fi", "Ethernet", or check Network Connections
- Linux: Run `ip addr` or `ifconfig` (e.g., "eth0", "wlan0")
- macOS: Run `ifconfig` (e.g., "en0", "en1")

## Usage

### Step 1: Capture Traffic

Run the packet capture script:

```bash
python 41_packet_capture.py
```

**Note**: May require administrator/root privileges:
- Windows: Run as Administrator
- Linux/macOS: `sudo python 41_packet_capture.py`

The script will:
- Capture packets from the specified interface
- Process them into flows
- Extract NSL-KDD features
- Save results to `nslkdd_live_capture.csv`

Press `Ctrl+C` to stop capture early (will flush and save data).

### Step 2: Analyze for Attacks

Process the captured data with ML models:

```bash
python process_model.py
```

This will:
- Load the captured feature data
- Process and align features for each model
- Run predictions for DoS, Probe, R2L, and U2R attacks
- Display attack probabilities and suspected attack types

## Output

### Capture Output
`nslkdd_live_capture.csv` contains 41 NSL-KDD features per flow:
- Connection features: duration, protocol_type, service, flag, bytes transferred
- Content features: login attempts, root access, file operations
- Traffic features: connection counts, error rates, service distribution
- Host features: destination host statistics

### Detection Output
Console output shows:
```
========= IDS SUMMARY =========
DoS: 15.20% packets suspicious (avg probability 0.152)
Probe: 3.40% packets suspicious (avg probability 0.034)
R2L: 0.00% packets suspicious (avg probability 0.000)
U2R: 0.00% packets suspicious (avg probability 0.000)

⚠️ Detected possible attacks: DoS, Probe
```

## NSL-KDD Features Explained

### Basic Features (9)
- **duration**: Length of connection in seconds
- **protocol_type**: tcp, udp, icmp
- **service**: http, ftp, smtp, etc.
- **flag**: Connection status (SF, S0, REJ, etc.)
- **src_bytes/dst_bytes**: Data bytes transferred
- **land**: 1 if connection is from/to same host/port
- **wrong_fragment**: Number of wrong fragments
- **urgent**: Number of urgent packets

### Content Features (13)
Features related to suspicious behavior (many are placeholders requiring deep packet inspection):
- **hot**: Number of hot indicators
- **num_failed_logins**: Failed login attempts
- **logged_in**: 1 if successfully logged in
- **num_compromised**: Number of compromised conditions
- **root_shell/su_attempted**: Root access attempts
- **num_file_creations**: File creation operations
- And more...

### Traffic Features (9)
Computed using a 2-second time window:
- **count**: Connections to same host
- **srv_count**: Connections to same service
- **serror_rate/rerror_rate**: Connection error rates
- **same_srv_rate**: % of connections to same service
- **diff_srv_rate**: % of connections to different services

### Host-based Features (10)
Statistics for connections to destination hosts (computed over 100-connection window):
- **dst_host_count**: Connections to destination host
- **dst_host_srv_count**: Connections to same service on destination
- **dst_host_same_srv_rate**: % same service
- **dst_host_serror_rate**: SYN error rate
- And more...

## Limitations & Notes

### Feature Extraction Limitations
- **Content features** (hot, num_failed_logins, logged_in, etc.) require deep packet inspection and are set to 0 as placeholders
- **Application-layer analysis** is not performed; only transport/network layer data is used
- **Error rate calculations** use heuristics based on TCP flags
- **Host statistics** use simplified time windows

### Best Practices
- Capture sufficient traffic (500+ packets) for meaningful analysis
- Run in controlled environment first to understand baseline
- Some attacks may require longer capture periods
- Models are only as good as their training data

### Privacy & Legal
- Only capture traffic on networks you own or have permission to monitor
- Be aware of privacy laws in your jurisdiction
- Captured data may contain sensitive information

## Troubleshooting

**"Permission denied" or "Interface not found"**
- Run with administrator/sudo privileges
- Verify interface name is correct
- Check Wireshark is installed and accessible

**"Model or scaler not found"**
- Ensure all 8 model files (.pkl) are in the script directory
- Check file names match exactly

**"Feature mismatch" errors**
- Models expect specific feature sets from their training
- Script attempts automatic alignment but may need model retraining

**Low detection rates**
- Capture more packets for better statistics
- Ensure you're capturing relevant traffic
- Models may need retraining on current attack patterns

## Attack Types Detected

- **DoS (Denial of Service)**: SYN floods, ping floods, resource exhaustion
- **Probe**: Port scans, network reconnaissance, vulnerability scanning  
- **R2L (Remote to Local)**: Unauthorized access from remote machine (password guessing, exploits)
- **U2R (User to Root)**: Privilege escalation attacks

## Future Improvements

- Deep packet inspection for content features
- Real-time alerting system
- Web-based dashboard
- Support for additional protocols
- Model retraining pipeline
- Packet capture optimization

## License

This is an educational/research tool. Use responsibly and legally.

## References

- NSL-KDD Dataset: [UNB NSL-KDD](https://www.unb.ca/cic/datasets/nsl.html)
- PyShark Documentation: [PyShark](https://github.com/KimiNewt/pyshark)