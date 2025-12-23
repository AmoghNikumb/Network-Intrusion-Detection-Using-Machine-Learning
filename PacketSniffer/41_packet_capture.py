# capture_nsl_kdd_features.py
"""
Live capture -> NSL-KDD 41-feature CSV (best-effort)

Run: python capture_nsl_kdd_features.py

Notes:
- Requires pyshark (which needs tshark installed)
- Script computes many NSL-KDD features from live traffic by aggregating flows.
- Some NSL-KDD features cannot be derived from network traffic alone; those are filled with placeholders (0) and marked.
- This is a starting point — extend heuristics & windows as needed.
"""

import pyshark
import time
import os
import csv
import socket
from collections import defaultdict, deque
from datetime import datetime, timedelta

# ========== CONFIG ==========
INTERFACE = 'Wi-Fi'   # change to your device name or pyshark interface string
PACKET_LIMIT = 50    # stop after this many packets (or set None to run until manual stop)
FLOW_TIMEOUT = 60.0   # seconds: if a flow is idle for this long we flush it
HOST_WINDOW = 60.0    # seconds: time window for counting host-level features
OUTPUT_CSV = "nslkdd_live_capture.csv"
# ===========================

# NSL-KDD 41 column names (standard order used in many variants)
NSL_COLUMNS = [
 "duration","protocol_type","service","flag","src_bytes","dst_bytes","land",
 "wrong_fragment","urgent","hot","num_failed_logins","logged_in","num_compromised",
 "root_shell","su_attempted","num_root","num_file_creations","num_shells",
 "num_access_files","num_outbound_cmds","is_host_login","is_guest_login",
 "count","srv_count","serror_rate","srv_serror_rate","rerror_rate",
 "srv_rerror_rate","same_srv_rate","diff_srv_rate","srv_diff_host_rate",
 "dst_host_count","dst_host_srv_count","dst_host_same_srv_rate","dst_host_diff_srv_rate",
 "dst_host_same_src_port_rate","dst_host_srv_diff_host_rate","dst_host_serror_rate",
 "dst_host_srv_serror_rate","dst_host_rerror_rate","dst_host_srv_rerror_rate","label"
]

# Helper: map common ports to service names (extend as needed)
PORT_TO_SERVICE = {
    80: "http", 443: "https", 21: "ftp", 22: "ssh", 23: "telnet", 25: "smtp",
    53: "domain", 110: "pop3", 143: "imap", 3306: "mysql", 3389: "rdp", 139: "netbios",
}

def port_to_service(port):
    try:
        p = int(port)
        return PORT_TO_SERVICE.get(p, "other")
    except Exception:
        return "other"

def tcp_flags_from_packet(pkt):
    try:
        flags = pkt.tcp.flags
        # pyshark returns flags as hex sometimes; map to small set: S (SYN), F (FIN), R (RST), P (PUSH), A (ACK)
        s = str(flags)
        # simple heuristic: check hex or strings
        if '0x' in s:
            # convert to int and test bits (tcp header flags lower 6 bits)
            v = int(s, 16)
            # map
            names = []
            if v & 0x02: names.append('S')  # SYN
            if v & 0x01: names.append('F')  # FIN
            if v & 0x04: names.append('R')  # RST
            if v & 0x08: names.append('P')  # PSH
            if v & 0x10: names.append('A')  # ACK
            return ''.join(names) or 'UNK'
        else:
            return s
    except Exception:
        return 'UNK'

# Flow record structure (dictionary of properties)
class FlowRecord:
    def __init__(self, first_ts, src_ip, dst_ip, src_port, dst_port, proto):
        self.first_ts = first_ts
        self.last_ts = first_ts
        self.src_ip = src_ip
        self.dst_ip = dst_ip
        self.src_port = src_port
        self.dst_port = dst_port
        self.proto = proto  # 'tcp'/'udp'/etc
        self.src_bytes = 0
        self.dst_bytes = 0
        self.pkt_count = 0
        self.tcp_flags = []  # collect flag strings
        self.last_packet_ts = first_ts

    def update(self, pkt_len, ts, src_is_local):
        self.pkt_count += 1
        self.last_ts = ts
        self.last_packet_ts = ts
        # assume bytes field is packet length; heuristics to split bytes
        if src_is_local:
            self.src_bytes += pkt_len
        else:
            self.dst_bytes += pkt_len

# host-level sliding window stats
class HostWindow:
    def __init__(self):
        self.conn_times = deque()  # (timestamp, flow_id)
        self.services = defaultdict(int)  # count of services seen in window

# Globals
flows = {}  # key: (src, dst, sport, dport, proto) -> FlowRecord
last_flow_flush = time.time()
host_stats = defaultdict(HostWindow)  # keyed by src_ip
dst_host_stats = defaultdict(HostWindow)  # keyed by dst_ip
output_rows = []

# Utility: key normalization (make 5-tuple normalized to direction)
def flow_key(src, dst, sport, dport, proto):
    return (src, dst, int(sport) if sport is not None else 0, int(dport) if dport is not None else 0, proto.lower() if proto else "ip")

def flush_flow(key):
    """Compute NSL-like features for a flow and append to output_rows"""
    fr = flows.pop(key, None)
    if not fr:
        return
    # basic fields
    duration = max(0.0, fr.last_ts - fr.first_ts)
    protocol_type = fr.proto.lower() if fr.proto else "other"
    service = port_to_service(fr.dst_port)
    flag = ','.join(fr.tcp_flags) if fr.tcp_flags else 'NA'
    src_bytes = fr.src_bytes
    dst_bytes = fr.dst_bytes
    land = int(fr.src_ip == fr.dst_ip)
    wrong_fragment = 0
    urgent = 0
    # placeholders for hard-to-get fields
    hot = 0
    num_failed_logins = 0
    logged_in = 0
    num_compromised = 0
    root_shell = 0
    su_attempted = 0
    num_root = 0
    num_file_creations = 0
    num_shells = 0
    num_access_files = 0
    num_outbound_cmds = 0
    is_host_login = 0
    is_guest_login = 0
    label = 0

    # host-window counts (simple counts within HOST_WINDOW seconds)
    now = fr.last_ts
    src_win = host_stats.get(fr.src_ip)
    dst_win = dst_host_stats.get(fr.dst_ip)

    # compute 'count' = number of connections from this src to any dst in HOST_WINDOW
    count = 0
    srv_count = 0
    same_srv_rate = 0.0
    diff_srv_rate = 0.0
    srv_diff_host_rate = 0.0

    if src_win:
        # purge old entries
        cutoff = now - HOST_WINDOW
        while src_win.conn_times and src_win.conn_times[0][0] < cutoff:
            src_win.conn_times.popleft()
        count = len(src_win.conn_times)
        # srv_count = number of connections to same service (approximated by counting service name)
        srv_count = src_win.services.get(service, 0)
        # same_srv_rate = srv_count / count (safe guard)
        same_srv_rate = srv_count / count if count > 0 else 0.0
        diff_srv_rate = (count - srv_count) / count if count > 0 else 0.0
    else:
        count = 0
        srv_count = 0
        same_srv_rate = 0.0
        diff_srv_rate = 0.0

    # For error rates (serror_rate, rerror_rate) we need to look at flags for failures/resets
    # We'll use heuristics:
    serror_count = 0
    srv_serror_count = 0
    rerror_count = 0
    srv_rerror_count = 0
    # serror: look for RST with no ACK maybe -> RST only; rerror: SYN errors, etc. Heuristic only.
    # Count RST occurrences in fr.tcp_flags
    for f in fr.tcp_flags:
        if 'R' in f:
            rerror_count += 1
        if 'S' in f and 'A' not in f:
            serror_count += 1

    serror_rate = serror_count / fr.pkt_count if fr.pkt_count > 0 else 0.0
    srv_serror_rate = srv_serror_count / srv_count if srv_count > 0 else 0.0
    rerror_rate = rerror_count / fr.pkt_count if fr.pkt_count > 0 else 0.0
    srv_rerror_rate = srv_rerror_count / srv_count if srv_count > 0 else 0.0

    # destination-host aggregated features (counts of connections to this dst)
    dst_count = 0
    dst_srv_count = 0
    dst_same_srv_rate = 0.0
    dst_diff_srv_rate = 0.0
    dst_same_src_port_rate = 0.0
    dst_srv_diff_host_rate = 0.0
    # try get from dst_win
    if dst_win:
        cutoff = now - HOST_WINDOW
        while dst_win.conn_times and dst_win.conn_times[0][0] < cutoff:
            dst_win.conn_times.popleft()
        dst_count = len(dst_win.conn_times)
        dst_srv_count = dst_win.services.get(service, 0)
        dst_same_srv_rate = dst_srv_count / dst_count if dst_count > 0 else 0.0
        dst_diff_srv_rate = (dst_count - dst_srv_count) / dst_count if dst_count > 0 else 0.0
        # same_src_port_rate approximated by how many flows to this dst used the same src port
        # (we didn't maintain per-src-port stats; placeholder)
        dst_same_src_port_rate = 0.0
        dst_srv_diff_host_rate = 0.0

    # craft feature row (41 columns)
    row = {
        "duration": duration,
        "protocol_type": protocol_type,
        "service": service,
        "flag": flag,
        "src_bytes": src_bytes,
        "dst_bytes": dst_bytes,
        "land": land,
        "wrong_fragment": wrong_fragment,
        "urgent": urgent,
        "hot": hot,
        "num_failed_logins": num_failed_logins,
        "logged_in": logged_in,
        "num_compromised": num_compromised,
        "root_shell": root_shell,
        "su_attempted": su_attempted,
        "num_root": num_root,
        "num_file_creations": num_file_creations,
        "num_shells": num_shells,
        "num_access_files": num_access_files,
        "num_outbound_cmds": num_outbound_cmds,
        "is_host_login": is_host_login,
        "is_guest_login": is_guest_login,
        "count": count,
        "srv_count": srv_count,
        "serror_rate": round(serror_rate, 3),
        "srv_serror_rate": round(srv_serror_rate, 3),
        "rerror_rate": round(rerror_rate, 3),
        "srv_rerror_rate": round(srv_rerror_rate, 3),
        "same_srv_rate": round(same_srv_rate, 3),
        "diff_srv_rate": round(diff_srv_rate, 3),
        "srv_diff_host_rate": round(srv_diff_host_rate, 3),
        "dst_host_count": dst_count,
        "dst_host_srv_count": dst_srv_count,
        "dst_host_same_srv_rate": round(dst_same_srv_rate, 3),
        "dst_host_diff_srv_rate": round(dst_diff_srv_rate, 3),
        "dst_host_same_src_port_rate": round(dst_same_src_port_rate, 3),
        "dst_host_srv_diff_host_rate": round(dst_srv_diff_host_rate, 3),
        "dst_host_serror_rate": 0.0,
        "dst_host_srv_serror_rate": 0.0,
        "dst_host_rerror_rate": 0.0,
        "dst_host_srv_rerror_rate": 0.0,
        "label": label
    }
    output_rows.append(row)

def update_host_windows(ts, src_ip, dst_ip, service):
    # update host windows for counting
    src_win = host_stats[src_ip]
    dst_win = dst_host_stats[dst_ip]
    src_win.conn_times.append((ts, (src_ip, dst_ip, service)))
    src_win.services[service] += 1
    dst_win.conn_times.append((ts, (src_ip, dst_ip, service)))
    dst_win.services[service] += 1

def process_packet(pkt):
    ts = float(pkt.sniff_timestamp)  # seconds epoch
    # get IP layer
    try:
        ip_layer = pkt.ip
        src = ip_layer.src
        dst = ip_layer.dst
        proto = pkt.transport_layer.lower() if pkt.transport_layer else 'ip'
    except Exception:
        # non-IP packet
        return

    # ports for tcp/udp
    sport = None
    dport = None
    if proto == 'tcp' and hasattr(pkt, 'tcp'):
        sport = int(getattr(pkt.tcp, 'srcport', 0) or 0)
        dport = int(getattr(pkt.tcp, 'dstport', 0) or 0)
    elif proto == 'udp' and hasattr(pkt, 'udp'):
        sport = int(getattr(pkt.udp, 'srcport', 0) or 0)
        dport = int(getattr(pkt.udp, 'dstport', 0) or 0)

    key = flow_key(src, dst, sport, dport, proto)
    pkt_len = int(getattr(pkt, 'length', 0) or 0)

    # local vs remote heuristic (assume capture host's subnet unknown -> mark src local if source IP matches capture host? can't reliably know)
    # For demo, assume flows where src is private IPv4 address belong to local side
    def is_private(ip):
        try:
            # simple IPv4 private tests
            o = ip.split('.')
            a,b,c,d = [int(x) for x in o]
            if a==10: return True
            if a==172 and 16 <= b <= 31: return True
            if a==192 and b==168: return True
            return False
        except Exception:
            return False

    src_is_local = is_private(src)

    if key not in flows:
        flows[key] = FlowRecord(ts, src, dst, sport or 0, dport or 0, proto)
    fr = flows[key]
    fr.update(pkt_len, ts, src_is_local)

    # tcp flags
    if proto == 'tcp' and hasattr(pkt, 'tcp'):
        flags = tcp_flags_from_packet(pkt)
        if flags:
            fr.tcp_flags.append(flags)

    # update host-level windows
    service = port_to_service(dport)
    update_host_windows(ts, src, dst, service)

    # check flow idle timeout & flush
    # if last packet in flow older than FLOW_TIMEOUT -> flush
    cutoff = time.time() - FLOW_TIMEOUT
    # we flush flows whose last_packet_ts < (now - FLOW_TIMEOUT) - but careful: sniff_timestamp vs time.time()
    now = time.time()
    to_flush = []
    for k, f in list(flows.items()):
        # compare using real epoch seconds as used above
        if now - f.last_packet_ts > FLOW_TIMEOUT:
            to_flush.append(k)
    for k in to_flush:
        flush_flow(k)

def write_output_csv(path):
    # ensure output_rows exist
    if not output_rows:
        print("[!] No rows to write")
        return
    # write rows with NSL_COLUMNS order
    with open(path, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=NSL_COLUMNS)
        writer.writeheader()
        for r in output_rows:
            # ensure all keys exist
            out = {c: r.get(c, 0) for c in NSL_COLUMNS}
            writer.writerow(out)
    print(f"[+] Wrote {len(output_rows)} records to {path}")

def main():
    print("[*] Starting capture (interface=%s) ..." % INTERFACE)
    cap = pyshark.LiveCapture(interface=INTERFACE)
    pkt_counter = 0
    try:
        for pkt in cap.sniff_continuously(packet_count=PACKET_LIMIT):
            pkt_counter += 1
            if pkt_counter % 25 == 0:
                print(f"[+] Packets captured: {pkt_counter}   flows tracked: {len(flows)}   output rows: {len(output_rows)}")
            try:
                process_packet(pkt)
            except Exception as e:
                print("Packet processing error:", e)
            # optional: flush if we've reached limits
        # after loop, flush remaining flows
        for k in list(flows.keys()):
            flush_flow(k)
        write_output_csv(OUTPUT_CSV)
    except KeyboardInterrupt:
        print("[!] Manual interrupt - flushing remaining flows ...")
        for k in list(flows.keys()):
            flush_flow(k)
        write_output_csv(OUTPUT_CSV)
    except Exception as e:
        print("Fatal capture error:", e)
        for k in list(flows.keys()):
            flush_flow(k)
        write_output_csv(OUTPUT_CSV)
    finally:
        try:
            cap.close()
        except Exception:
            pass

if __name__ == "__main__":
    main()
