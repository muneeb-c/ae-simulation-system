from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

@dataclass
class FullAEParams:
    ## Run Control Parameters
    run_time: float = 480.0 # Total simulated time
    warmup_time: float = 0.0 # Time to warm up
    random_seed: int = 42 # Random seed for reproducibility
    n_reps: int = 10 # Number of replications for experiments

    ## Arrival Parameters 
    #mean_interarrival_time: float = 5.0 # Mean interarrival time
    # (-0.001 + EXPO(15.5))
    interarrival_time: float = 15.5 
    interarrival_shift: float = -0.001

    ## Capacity Parameters
    n_clerks: int = 1 # Number of clerks
    n_nurses: int = 2 # Number of nurses
    n_doctors: int = 2 # Number of doctors
    n_test_units: int = 1 # Number of test units
    n_treatment_bays: int = 2 # Number of treatment bays

    ## Service Time Parameters 
    
    #mean_registration_time: float = 3.0 # Mean registration time
    # (-0.5 + GAMM(0.563, 2.16))
    registration_shape: float = 0.563
    registration_scale: float = 2.16
    registration_shift: float = -0.5
    
    #mean_triage_time: float = 7.0 # Mean triage time
    # (-0.5 + EXPO(1.01))
    triage_time: float = 1.01
    triage_shift: float = -0.5
    
    #mean_consultation_time: float = 15.0 # Mean consultation time
    # (WEIB(13.1, 0.505))
    consultation_scale: float = 13.1
    consultation_shape: float = 0.505
    
    #mean_test_time: float = 20.0 # Mean tests stage time
    # (-0.001 + EXPO(2.56))
    test_time: float = 2.56
    test_shift: float = -0.001
    
    #mean_treatment_time: float = 25.0 # Mean treatment/observation time
    # (0.999 + WEIB(0.216, 0.259))
    treatment_scale: float = 0.216
    treatment_shape: float = 0.259
    treatment_shift: float = 0.999
    
    mean_review_time: float = 8.0 # Mean review time

    ## Routing Parameters
    ### After Consultation
    p_discharge_after_consult: float = 0.5 # Probability of discharge after consultation
    p_tests_after_consult: float = 0.3 # Probability of being sent for tests after consultation
    p_treatment_after_consult: float = 0.15 # Probability of being sent for treatment after consultation
    p_admit_after_consult: float = 0.05 # Probability of being admitted to hospital after consultation

    ### After Tests
    p_discharge_after_tests: float = 0.70 # Probability of discharge after tests
    p_treatment_after_tests: float = 0.20 # Probability of being sent for treatment after tests
    p_admit_after_tests: float = 0.10 # Probability of being admitted to hospital after tests

    ## After Treatment
    p_discharge_after_treatment: float = 0.85 # Probability of discharge after treatment
    p_admit_after_treatment: float = 0.15 # Probability of being admitted to hospital after treatment

    ## Downtime Parameters
    ### Downtime Flags
    enable_clerk_downtime: bool = False # Downtime for clerks
    enable_nurse_downtime: bool = False # Downtime for nurses
    enable_doctor_downtime: bool = False # Downtime for doctors
    enable_test_unit_downtime: bool = False # Downtime for test units
    enable_treatment_bay_downtime: bool = False # Downtime for treatment bays

    ### Downtime Settings
    clerk_downtime_interval: float = 60.0 # Mean time between clerk downtimes
    clerk_downtime_duration: float = 10.0 # Mean duration length of clerk downtime

    nurse_downtime_interval: float = 60.0 # Mean time between nurse downtimes
    nurse_downtime_duration: float = 10.0 # Mean duration length of nurse downtime

    doctor_downtime_interval: float = 60.0 # Mean time between doctor downtimes
    doctor_downtime_duration: float = 10.0 # Mean duration length of doctor downtime

    test_unit_downtime_interval: float = 120.0 # Mean time between test unit downtimes
    test_unit_downtime_duration: float = 20.0 # Mean duration length of test unit downtime

    treatment_bay_downtime_interval: float = 120.0 # Mean time between treatment bay downtimes
    treatment_bay_downtime_duration: float = 20.0 # Mean duration length of treatment bay downtime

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
        
        #if self.mean_interarrival_time <= 0:
        #    raise ValueError("mean_interarrival_time must be positive.")
        
        if self.interarrival_time <= 0:
            raise ValueError("interarrival_time must be positive.")
        
        if self.n_clerks <= 0:
            raise ValueError("n_clerks must be positive.")
        
        if self.n_nurses <= 0:
            raise ValueError("n_nurses must be positive.")
        
        if self.n_doctors <= 0:
            raise ValueError("n_doctors must be positive.")
        
        if self.n_test_units <= 0:
            raise ValueError("n_test_units must be positive.")
        
        if self.n_treatment_bays <= 0:
            raise ValueError("n_treatment_bays must be positive.")
        
        #if self.mean_registration_time <= 0:
        #    raise ValueError("mean_registration_time must be positive.")
        
        if self.registration_shape <= 0:
            raise ValueError("registration_shape must be positive.")
        
        if self.registration_scale <= 0:
            raise ValueError("registration_scale must be positive.")
        
        #if self.mean_triage_time <= 0:
        #    raise ValueError("mean_triage_time must be positive.")
        
        if self.triage_time <= 0:
            raise ValueError("triage_time must be positive.")
        
        #if self.mean_consultation_time <= 0:
        #    raise ValueError("mean_consultation_time must be positive.")
        
        if self.consultation_scale <= 0:
            raise ValueError("consultation_scale must be positive.")
        
        if self.consultation_shape <= 0:
            raise ValueError("consultation_shape must be positive.")
        
        #if self.mean_test_time <= 0:
        #    raise ValueError("mean_test_time must be positive.")
        
        if self.test_time <= 0:
            raise ValueError("test_time must be positive.")
        
        #if self.mean_treatment_time <= 0:
        #    raise ValueError("mean_treatment_time must be positive.")
        
        if self.treatment_scale <= 0:
            raise ValueError("treatment_scale must be positive.")
        
        if self.treatment_shape <= 0:
            raise ValueError("treatment_shape must be positive.")
        
        if self.mean_review_time <= 0:
            raise ValueError("mean_review_time must be positive.")
        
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
            
        if self.enable_test_unit_downtime:
            if self.test_unit_downtime_interval <= 0:
                raise ValueError("test_unit_downtime_interval must be positive.")
            if self.test_unit_downtime_duration <= 0:
                raise ValueError("test_unit_downtime_duration must be positive.")
            
        if self.enable_treatment_bay_downtime:
            if self.treatment_bay_downtime_interval <= 0:
                raise ValueError("treatment_bay_downtime_interval must be positive.")
            if self.treatment_bay_downtime_duration <= 0:
                raise ValueError("treatment_bay_downtime_duration must be positive.")
