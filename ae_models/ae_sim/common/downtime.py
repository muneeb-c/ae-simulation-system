from __future__ import annotations

import random

import simpy

def sample_exponential(rng: random.Random, mean: float) -> float:
    if mean <= 0:
        return 0.0
    return rng.expovariate(1.0 / mean)

def resource_downtime_process(
    env: simpy.Environment, 
    rng: random.Random, 
    resource: simpy.Resource, 
    downtime_interval: float, 
    downtime_duration: float, 
    name: str | None = None
):
    while True:
        time_to_next_downtime = sample_exponential(rng, downtime_interval)
        yield env.timeout(time_to_next_downtime)
        
        if resource.capacity <= 0:
            continue
        
        with resource.request() as req:
            yield req
            sampled_downtime_duration = sample_exponential(rng, downtime_duration)
            yield env.timeout(sampled_downtime_duration)
            
            