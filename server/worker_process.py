from common.models import LightTiming


def compute_new_timing(traffic_data):
    
    MIN_DURATION = 10
    MAX_DURATION = 60
    
    
    CAR_WEIGHT = 1.0
    PED_WEIGHT = 0.8

    cars = traffic_data.cars_count
    peds = traffic_data.pedestrians_waiting

   
    car_demand = cars * CAR_WEIGHT
    ped_demand = peds * PED_WEIGHT
    total_demand = car_demand + ped_demand

   
    target_cycle = 20 + total_demand * 2
    
    if total_demand == 0:
        green = MIN_DURATION
        red = MIN_DURATION
    else:
        green_ratio = car_demand / total_demand
        
        raw_green = target_cycle * green_ratio
        raw_red = target_cycle - raw_green
        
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

    cycle_end_times = {}

    latest_data = {}

    while True:
        traffic_data = queue.get()
        intersection_id = traffic_data.intersection_id
        
        
        latest_data[intersection_id] = traffic_data
        
        current_time = time.time()
        
        
        if intersection_id not in cycle_end_times:
            cycle_end_times[intersection_id] = 0
            
        
        if current_time >= cycle_end_times[intersection_id]:
            
            new_timing = compute_new_timing(latest_data[intersection_id])

            with timings_lock:
                traffic_timings[intersection_id] = new_timing

            cycle_duration = new_timing.green_duration + new_timing.red_duration
            cycle_end_times[intersection_id] = current_time + cycle_duration
            
            print(f"[Worker] Cycle updated for {intersection_id}. Next update in {cycle_duration:.1f}s")
        else:
            pass
