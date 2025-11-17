from common.models import LightTiming


def compute_new_timing(traffic_data):
    # Basic congestion logic
    cars = traffic_data.cars_count
    peds = traffic_data.pedestrians_waiting

    green = min(60, 10 + cars * 0.8)
    red = min(60, 10 + peds * 0.5)

    return LightTiming(
        intersection_id=traffic_data.intersection_id,
        green_duration=green,
        red_duration=red
    )

def worker_main(queue, traffic_timings, timings_lock):
    while True:
        traffic_data = queue.get()
        new_timing = compute_new_timing(traffic_data)

        with timings_lock:
            traffic_timings[traffic_data.intersection_id] = new_timing

        print(f"[Worker] Updated timing for {traffic_data.intersection_id}")
