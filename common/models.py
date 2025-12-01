import pickle
from dataclasses import dataclass
import time

@dataclass
class TrafficData:
    intersection_id: str
    cars_count: int
    pedestrians_waiting: int
    timestamp: float = time.time()

@dataclass
class LightTiming:
    intersection_id: str
    green_duration: float
    red_duration: float
    timestamp: float = 0.0
