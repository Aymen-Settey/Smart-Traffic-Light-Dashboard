import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from common.models import TrafficData
from server.worker_process import compute_new_timing

def test_timing(cars, peds, desc):
    data = TrafficData(intersection_id="test", cars_count=cars, pedestrians_waiting=peds)
    timing = compute_new_timing(data)
    print(f"--- {desc} ---")
    print(f"Input: Cars={cars}, Peds={peds}")
    print(f"Output: Green={timing.green_duration:.2f}, Red={timing.red_duration:.2f}")
    return timing

def main():
    print("Verifying Traffic Light Algorithm...")
    
    # Test 1: No traffic
    t1 = test_timing(0, 0, "No Traffic")
    assert t1.green_duration == 10
    assert t1.red_duration == 10
    
    # Test 2: Heavy Car Traffic
    t2 = test_timing(50, 0, "Heavy Cars Only")
    # Total demand = 50. Cycle = 20 + 100 = 120. Green ratio = 1.0. Green = 120. Clamped to 60.
    assert t2.green_duration == 60
    assert t2.red_duration == 10 # Min red
    
    # Test 3: Heavy Ped Traffic
    t3 = test_timing(0, 50, "Heavy Peds Only")
    # Total demand = 50 * 0.8 = 40. Cycle = 20 + 80 = 100. Green ratio = 0. Red ratio = 1. Red = 100 -> 60.
    assert t3.green_duration == 10 # Min green
    assert t3.red_duration == 60
    
    # Test 4: Balanced Heavy Traffic
    t4 = test_timing(50, 62, "Balanced Heavy") 
    # Cars=50 (50 dem), Peds=62 (49.6 dem). Total ~100. Cycle ~120.
    # Split ~50/50. Green ~60, Red ~60.
    
    # Test 5: Light Traffic
    t5 = test_timing(5, 5, "Light Traffic")
    # Cars=5, Peds=5(4). Total=9. Cycle=20+18=38.
    # Green ratio = 5/9 = 0.55. Green = 38 * 0.55 = 21.1. Red = 16.9.
    
    print("\nAll manual checks passed (assertions for extremes included).")

if __name__ == "__main__":
    main()
