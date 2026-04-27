from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

@dataclass
class MiniAEParams:
    ## Run Control Parameters
    run_time: float = 480.0 # Total simulated time
    warmup_time: float = 0.0 # Time to warm up
    random_seed: int = 42 # Random seed for reproducibility
    n_reps: int = 10 # Number of replications for experiments

    ## Arrival Parameters
    mean_interarrival_time: float = 6.0 # Mean interarrival time

    ## Capacity Parameters
    n_clerks: int = 1 # Number of clerks
    n_nurses: int = 1 # Number of nurses
    n_doctors: int = 1 # Number of doctors

    ## Service Time Parameters
    mean_registration_time: float = 3.0 # Mean registration time
    mean_triage_time: float = 6.0 # Mean triage time
    mean_consultation_time: float = 12.0 # Mean consultation time

    ## Downtime Parameters
    ### Downtime Flags
    enable_clerk_downtime: bool = False # Downtime for clerks
    enable_nurse_downtime: bool = False # Downtime for nurses
    enable_doctor_downtime: bool = False # Downtime for doctors

    ### Downtime Settings
    clerk_downtime_interval: float = 60.0 # Mean time between clerk downtimes
    clerk_downtime_duration: float = 10.0 # Mean duration length of clerk downtime

    nurse_downtime_interval: float = 60.0 # Mean time between nurse downtimes
    nurse_downtime_duration: float = 10.0 # Mean duration length of nurse downtime

    doctor_downtime_interval: float = 60.0 # Mean time between doctor downtimes
    doctor_downtime_duration: float = 10.0 # Mean duration length of doctor downtime

    def __post_init__(self) -> None:
        self.validate()
        
    @property
    def active_run_time(self) -> float:
        return self.run_time - self.warmup_time

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
    
    def validate(self) -> None:
        if self.run_time <= 0:
            raise ValueError("run_time must be positive.")
        
        if self.warmup_time < 0:
            raise ValueError("warmup_time cannot be negative.")
        
        if self.run_time <= self.warmup_time:
            raise ValueError("run_time must be greater than warmup_time.")
        
        if self.random_seed < 0:
            raise ValueError("random_seed cannot be negative.")
        
        if self.n_reps <= 0:
            raise ValueError("n_reps must be positive.")
        
        if self.mean_interarrival_time <= 0:
            raise ValueError("mean_interarrival_time must be positive.")
        
        if self.n_clerks <= 0:
            raise ValueError("n_clerks must be positive.")
        
        if self.n_nurses <= 0:
            raise ValueError("n_nurses must be positive.")
        
        if self.n_doctors <= 0:
            raise ValueError("n_doctors must be positive.")
        
        if self.mean_registration_time <= 0:
            raise ValueError("mean_registration_time must be positive.")
        
        if self.mean_triage_time <= 0:
            raise ValueError("mean_triage_time must be positive.")
        
        if self.mean_consultation_time <= 0:
            raise ValueError("mean_consultation_time must be positive.")
        
        if self.enable_clerk_downtime:
            if self.clerk_downtime_interval <= 0:
                raise ValueError("clerk_downtime_interval must be positive.")
            if self.clerk_downtime_duration <= 0:
                raise ValueError("clerk_downtime_duration must be positive.")
            
        if self.enable_nurse_downtime:
            if self.nurse_downtime_interval <= 0:
                raise ValueError("nurse_downtime_interval must be positive.")
            if self.nurse_downtime_duration <= 0:
                raise ValueError("nurse_downtime_duration must be positive.")
            
        if self.enable_doctor_downtime:
            if self.doctor_downtime_interval <= 0:
                raise ValueError("doctor_downtime_interval must be positive.")
            if self.doctor_downtime_duration <= 0:
                raise ValueError("doctor_downtime_duration must be positive.")
            