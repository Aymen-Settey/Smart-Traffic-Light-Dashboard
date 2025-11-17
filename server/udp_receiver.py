import socket
import threading
from multiprocessing import Queue
from common.utils import deserialize

def start_udp_receiver(queue: Queue, udp_port: int):
    def run():
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("0.0.0.0", udp_port))

        print(f"[UDP] Listening on port {udp_port}")

        while True:
            data, addr = sock.recvfrom(4096)
            traffic_data = deserialize(data)
            print(f"[UDP] Received: {traffic_data}")

            queue.put(traffic_data)  # push into IPC queue

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
