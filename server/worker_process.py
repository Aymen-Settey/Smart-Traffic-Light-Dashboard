from common.models import LightTiming


def compute_new_timing(traffic_data):
    # Constants for timing constraints
    MIN_DURATION = 10
    MAX_DURATION = 60
    
    # Weights for demand calculation (cars generally need more time per unit)
    CAR_WEIGHT = 1.0
    PED_WEIGHT = 0.8

    cars = traffic_data.cars_count
    peds = traffic_data.pedestrians_waiting

    # Calculate weighted demand
    car_demand = cars * CAR_WEIGHT
    ped_demand = peds * PED_WEIGHT
    total_demand = car_demand + ped_demand

    # Determine total cycle time based on demand
    # Base cycle of 20s, increasing with demand
    # Cap total cycle at MAX_DURATION * 2 (120s) roughly, 
    # but individual phases are capped at MAX_DURATION.
    target_cycle = 20 + total_demand * 2
    
    if total_demand == 0:
        # Default balanced split if no traffic
        green = MIN_DURATION
        red = MIN_DURATION
    else:
        # Calculate split ratio
        green_ratio = car_demand / total_demand
        
        # Calculate raw times
        raw_green = target_cycle * green_ratio
        raw_red = target_cycle - raw_green
        
        # Apply constraints
        green = max(MIN_DURATION, min(MAX_DURATION, raw_green))
        red = max(MIN_DURATION, min(MAX_DURATION, raw_red))

    return LightTiming(
        intersection_id=traffic_data.intersection_id,
        green_duration=green,
        red_duration=red,
        timestamp=time.time()
    )

import time

def worker_main(queue, traffic_timings, timings_lock):
    # Track the end time of the current cycle for each intersection
    # intersection_id -> timestamp (float)
    cycle_end_times = {}
    
    # Track the latest data to use when the cycle ends
    # intersection_id -> TrafficData
    latest_data = {}

    while True:
        traffic_data = queue.get()
        intersection_id = traffic_data.intersection_id
        
        # Update latest data
        latest_data[intersection_id] = traffic_data
        
        current_time = time.time()
        
        # Initialize cycle end time if not present (first run)
        if intersection_id not in cycle_end_times:
            cycle_end_times[intersection_id] = 0
            
        # Check if current cycle has ended
        if current_time >= cycle_end_times[intersection_id]:
            # Compute new timing using the latest data
            new_timing = compute_new_timing(latest_data[intersection_id])

            with timings_lock:
                traffic_timings[intersection_id] = new_timing

            # Update cycle end time
            # Cycle duration = Green + Red
            cycle_duration = new_timing.green_duration + new_timing.red_duration
            cycle_end_times[intersection_id] = current_time + cycle_duration
            
            print(f"[Worker] Cycle updated for {intersection_id}. Next update in {cycle_duration:.1f}s")
        else:
            # Optional: Log that we are waiting (can be noisy)
            # remaining = cycle_end_times[intersection_id] - current_time
            # print(f"[Worker] Waiting for cycle end for {intersection_id}. Remaining: {remaining:.1f}s")
            pass
