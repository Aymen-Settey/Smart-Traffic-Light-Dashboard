import socket
from common.utils import deserialize
from dashboard.config import *

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_IP, TCP_PORT))

    data = sock.recv(4096)
    timings = deserialize(data)

    print("----- TRAFFIC LIGHT TIMINGS -----")
    for k, v in timings.items():
        print(f"{k}: GREEN={v.green_duration}s | RED={v.red_duration}s")

if __name__ == "__main__":
    main()
