import time
import sys

class DeterministicClock:
    def __init__(self):
        self._time = 0.0
        self.calls = 0
        
    def time(self):
        self._time += 0.010
        self.calls += 1
        return self._time

def patch_clock():
    clock = DeterministicClock()
    
    # Patch the global time module so any module using `time.time()` gets patched
    time.time = clock.time
    time.perf_counter = clock.time
    time.monotonic = clock.time
    
    # Patch local direct function references (from time import time) for project modules
    target_modules = ['myalgorithm', 'alns_optimizer', 'alns_bandit', 'hybrid_engine', 
                      'sequence_packer', 'micro_sa', 'geometry_oracle', 
                      'scheduling_agent', 'baseline_greedy', 'utils']
                      
    for mod_name in target_modules:
        if mod_name in sys.modules:
            mod = sys.modules[mod_name]
            # check if mod.time is the actual function (not the module)
            if hasattr(mod, 'time') and type(getattr(mod, 'time')).__name__ == 'builtin_function_or_method':
                setattr(mod, 'time', clock.time)
            if hasattr(mod, 'perf_counter') and type(getattr(mod, 'perf_counter')).__name__ == 'builtin_function_or_method':
                setattr(mod, 'perf_counter', clock.time)
            if hasattr(mod, 'monotonic') and type(getattr(mod, 'monotonic')).__name__ == 'builtin_function_or_method':
                setattr(mod, 'monotonic', clock.time)
                
    return clock
