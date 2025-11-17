import multiprocessing
from multiprocessing import Queue
from server.config import *
from server.udp_receiver import start_udp_receiver
from server.tcp_handler import start_tcp_server
from server.worker_process import worker_main
from server.shared_state import init_shared_state

def main():
    print("[Server] Starting Smart Traffic Controller...")

    # IPC Queue
    data_queue = Queue()

    # Shared state for workers/dashboard
    traffic_timings, timings_lock = init_shared_state()

    # Start UDP receiver thread
    start_udp_receiver(data_queue, UDP_PORT)

    # Start TCP dashboard server
    start_tcp_server(SERVER_HOST, TCP_PORT, traffic_timings, timings_lock)

    # Start worker processes
    workers = []
    for _ in range(NUM_WORKERS):
        p = multiprocessing.Process(
            target=worker_main,
            args=(data_queue, traffic_timings, timings_lock)
        )
        p.start()
        workers.append(p)

    print("[Server] Fully running.")

    for p in workers:
        p.join()

if __name__ == "__main__":
    main()
