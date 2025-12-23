import pyshark
import pandas as pd
import joblib
import numpy as np
import os
import sys
import itertools
import time
import threading

# ========== CONFIG ==========
INTERFACE = '\\Device\\NPF_{7CE7BE33-3F0A-4642-9BC1-EDB7CB9C7081}'
PACKET_LIMIT = 100
TIMEOUT = 10  # seconds
# =============================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Load trained models + scalers (optional if already available)
models = {}
scalers = {}
for name in ["DoS", "Probe", "R2L", "U2R"]:
    try:
        models[name] = joblib.load(os.path.join(SCRIPT_DIR, f"clf_{name}.pkl"))
        scalers[name] = joblib.load(os.path.join(SCRIPT_DIR, f"scaler_{name}.pkl"))
    except:
        pass

def safe_get(layer, attr, default=0, cast=float):
    """Safely extract field from PyShark packet layer."""
    try:
        value = getattr(layer, attr)
        return cast(value)
    except Exception:
        return default

def extract_features(packet):
    try:
        frame_len = safe_get(packet.frame_info, 'len')
        frame_time_delta = safe_get(packet.frame_info, 'time_delta')
        frame_time_relative = safe_get(packet.frame_info, 'time_relative')

        ip_len = ip_ttl = ip_flags = 0
        src_ip = dst_ip = None
        proto_tcp = proto_udp = proto_icmp = 0

        if hasattr(packet, 'ip'):
            ip_len = safe_get(packet.ip, 'len')
            ip_ttl = safe_get(packet.ip, 'ttl')
            ip_flags = safe_get(packet.ip, 'flags', cast=str)
            src_ip = packet.ip.src
            dst_ip = packet.ip.dst
            proto = packet.ip.proto
        else:
            proto = "OTHER"

        src_port = dst_port = tcp_flags = tcp_window = tcp_len = udp_len = 0
        tcp_ack = tcp_seq = 0

        if hasattr(packet, 'tcp'):
            proto_tcp = 1
            src_port = safe_get(packet.tcp, 'srcport')
            dst_port = safe_get(packet.tcp, 'dstport')
            tcp_flags = safe_get(packet.tcp, 'flags', cast=int)
            tcp_window = safe_get(packet.tcp, 'window_size_value')
            tcp_len = safe_get(packet.tcp, 'len')
            tcp_ack = safe_get(packet.tcp, 'ack', cast=int)
            tcp_seq = safe_get(packet.tcp, 'seq', cast=int)

        elif hasattr(packet, 'udp'):
            proto_udp = 1
            src_port = safe_get(packet.udp, 'srcport')
            dst_port = safe_get(packet.udp, 'dstport')
            udp_len = safe_get(packet.udp, 'length')

        elif hasattr(packet, 'icmp'):
            proto_icmp = 1

        payload_size = frame_len - ip_len if frame_len and ip_len else 0

        return [
            frame_len, ip_len, ip_ttl, str(ip_flags), proto_tcp, proto_udp, proto_icmp,
            src_port, dst_port, tcp_flags, tcp_window, tcp_len, udp_len,
            frame_time_delta, frame_time_relative,
            src_ip, dst_ip, tcp_ack, tcp_seq, payload_size
        ]

    except Exception:
        return None

def spinner():
    for ch in itertools.cycle(['|', '/', '-', '\\']):
        if not capturing:
            break
        sys.stdout.write(f'\r[+] Capturing packets... {ch}')
        sys.stdout.flush()
        time.sleep(0.1)
    sys.stdout.write('\rDone!            \n')

cap = pyshark.LiveCapture(interface=INTERFACE)
captured_data = []

columns = [
    "frame_len", "ip_len", "ip_ttl", "ip_flags",
    "proto_tcp", "proto_udp", "proto_icmp",
    "src_port", "dst_port", "tcp_flags", "tcp_window", "tcp_len", "udp_len",
    "frame_time_delta", "frame_time_relative",
    "ip_src", "ip_dst", "tcp_ack", "tcp_seq", "payload_size"
]

print("[*] Starting live packet capture and feature extraction...\n")

capturing = True
spinner_thread = threading.Thread(target=spinner)
spinner_thread.start()

packet_count = 0
start_time = time.time()

try:
    for packet in cap.sniff_continuously(packet_count=PACKET_LIMIT):
        if time.time() - start_time > TIMEOUT:
            print(f"\n[!] Timeout reached ({TIMEOUT}s). Stopping capture.")
            break

        packet_count += 1
        sys.stdout.write(f'\r[>] Processing packet #{packet_count}/{PACKET_LIMIT}')
        sys.stdout.flush()

        features = extract_features(packet)
        if features:
            captured_data.append(features)

except KeyboardInterrupt:
    print("\n[!] Capture manually stopped by user.")
except EOFError:
    print("\n[!] Capture stopped (EOF from tshark).")
finally:
    capturing = False
    spinner_thread.join()
    cap.close()

    df = pd.DataFrame(captured_data, columns=columns)
    output_file = os.path.join(SCRIPT_DIR, "captured_live_features.csv")
    df.to_csv(output_file, index=False)

    print(f"\n[+] Capture complete and saved to: {output_file}")
    print(f"[✓] Total packets processed: {packet_count}")
