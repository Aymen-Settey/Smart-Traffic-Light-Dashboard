import socket
import threading
from common.utils import serialize


def start_tcp_server(host, port, traffic_timings, timings_lock):
    def handle_client(conn, addr):
        # print(f"[TCP] Dashboard connected: {addr}") # Optional logging

        with timings_lock:
            data = serialize(dict(traffic_timings))
            length = len(data).to_bytes(4, 'big')

        conn.sendall(length + data)
        conn.close()

    def run():
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind((host, port))
        sock.listen()

        print(f"[TCP] Listening on {host}:{port}")

        while True:
            conn, addr = sock.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

    threading.Thread(target=run, daemon=True).start()
