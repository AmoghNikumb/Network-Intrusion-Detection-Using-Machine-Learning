# Quick script to detect available network interfaces for packet capture
import subprocess
import sys

print("=" * 60)
print("Available Network Interfaces for Packet Capture")
print("=" * 60)

try:
    result = subprocess.run(['tshark', '-D'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print(result.stdout)
        print("\n✅ Copy the interface number or name (e.g., 'Wi-Fi' or 'Ethernet')")
        print("   Then update: PacketSniffer/41_packet_capture.py")
        print("   Change:     INTERFACE = 'Wi-Fi'  →  INTERFACE = '<your-interface>'")
    else:
        print("❌ Error running tshark:")
        print(result.stderr)
        sys.exit(1)
except FileNotFoundError:
    print("❌ tshark not found!")
    print("Please install Wireshark first.")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
