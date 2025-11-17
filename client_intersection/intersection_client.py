import argparse
import socket
import time
import random
import uuid
from common.models import TrafficData
from common.utils import serialize

from client_intersection.config import *


def parse_intersection_id():
    parser = argparse.ArgumentParser(
        description="Smart traffic client for a single intersection."
    )
    parser.add_argument(
        "--id",
        dest="intersection_id",
        help="Unique intersection identifier (e.g. A1, B2).",
    )
    args = parser.parse_args()

    if args.intersection_id:
        return args.intersection_id

    # Fall back to a short random identifier to avoid collisions.
    return f"INT-{uuid.uuid4().hex[:4].upper()}"


def send_udp_data(intersection_id: str):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    while True:
        cars = random.randint(0, 50)
        peds = random.randint(0, 20)

        data = TrafficData(intersection_id, cars, peds)
        sock.sendto(serialize(data), (SERVER_IP, UDP_PORT))

        print(f"[Client {intersection_id}] Sent traffic data: {data}")

        time.sleep(3)

if __name__ == "__main__":
    intersection_id = parse_intersection_id()
    send_udp_data(intersection_id)
