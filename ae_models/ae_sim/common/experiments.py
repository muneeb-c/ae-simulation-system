from __future__ import annotations

import math
from statistics import mean, stdev
from typing import Any, Callable

# Runs the same scenario multiple times using different random seeds.
def multiple_replications(
    run_func: Callable[[Any], dict[str, float]], 
    params: Any, 
    n_reps: int | None = None
) -> list[dict[str, float]]:
    
    if n_reps is None:
        n_reps = params.n_reps
        
    if n_reps <= 0:
        raise ValueError("n_reps must be positive.")
    
    results: list[dict[str, float]] = []
    
    base_seed = params.random_seed
    
    for rep in range(n_reps):
        rep_params = _copy_params_with_seed(params, base_seed + rep)
        rep_results = run_func(rep_params)
        results.append(rep_results)
    
    return results

# Summarised replication results using mean, min, max, and standard deviation.
def summarise_replications(replication_results: list[dict[str, float]]) -> dict[str, dict[str, float]]:
    if not replication_results:
        raise ValueError("No replication results to summarise.")
    
    metric_names = replication_results[0].keys()
    summary: dict[str, dict[str, float]] = {}
    
    for metric in metric_names:
        values = [result[metric] for result in replication_results]
        
        summary[metric] ={
            "mean": mean(values),
            "min": min(values),
            "max": max(values),
            "stdev": stdev(values) if len(values) > 1 else 0.0,
        }
        
    return summary

# Calculates an approximate 95% confidence interval.
def confidence_interval(values: list[float]) -> tuple[float, float]:
    if not values:
        raise ValueError("No values provided.")
    
    sample_mean = mean(values)
    
    if len(values) == 1:
        return sample_mean, sample_mean
    
    sample_stdev = stdev(values)
    margin = 1.96 * (sample_stdev / math.sqrt(len(values)))
    
    return sample_mean - margin, sample_mean + margin

# Summarised replication outputs and includes confidence intervals.
def summarise_replications_with_ci(replication_results: list[dict[str, float]]) -> dict[str, dict[str, float]]:
    
    if not replication_results:
        raise ValueError("No replication results to summarise.")
    
    metric_names = replication_results[0].keys()
    summary: dict[str, dict[str, float]] = {}
    
    for metric in metric_names:
        values = [result[metric] for result in replication_results]
        
        ci_low, ci_high = confidence_interval(values)
        
        summary[metric] = {
            "mean": mean(values),
            "min": min(values),
            "max": max(values),
            "stdev": stdev(values) if len(values) > 1 else 0.0,
            "ci_low": ci_low,
            "ci_high": ci_high,
        }
        
    return summary

# Copies the parameter object and updates the random seed for each replication.
def _copy_params_with_seed(params: Any, new_seed: int) -> Any:
    if not hasattr(params, "to_dict"):
        raise ValueError("Params object must have a to_dict method.")
    
    data = params.to_dict()
    data["random_seed"] = new_seed
    return type(params)(**data)

