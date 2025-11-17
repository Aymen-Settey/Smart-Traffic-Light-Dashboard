from multiprocessing import Manager

_manager = None
_traffic_timings = None
_timings_lock = None

def init_shared_state():
    """Initialize shared traffic timing state once and return it."""
    global _manager, _traffic_timings, _timings_lock
    if _manager is None:
        _manager = Manager()
        _traffic_timings = _manager.dict()  # intersection_id -> LightTiming
        _timings_lock = _manager.Lock()
    return _traffic_timings, _timings_lock
