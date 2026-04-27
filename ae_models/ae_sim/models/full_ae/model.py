from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any

import simpy

from ae_sim.common.downtime import resource_downtime_process
from .params import FullAEParams

# Implements the simulation logic for the Full A&E model.
# UsesSimPy to represent resource, and records waiting tmes, queue lengths, resource utilisation, and pathway outcomes

# Sampler Function used to generate stoachastic service and arrival times.
def sample_exponential(rng: random.Random, mean: float) -> float:
    if mean <= 0:
        return 0.0
    return rng.expovariate(1.0 / mean)

# Sampler Function from a shifted exponential distribution.
def sample_exponential_shift(rng: random.Random, mean: float, shift: float = 0.0) -> float:
    if mean <= 0:
        return max(0.0, shift)
    value = shift + rng.expovariate(1.0 / mean)
    return max(0.0, value)

# Sampler Function from a gamma distribution for fitted service time behaviour.
def sample_gamma(rng: random.Random, shape: float, scale: float, shift: float = 0.0) -> float:
    value = shift + rng.gammavariate(shape, scale)
    return max(0.0, value)

# Sampler Function from a Weibill distribution for fitted consultation/treatment times.
def sample_weibull(rng: random.Random, scale: float, shape: float, shift: float = 0.0) -> float:
    value = shift + rng.weibullvariate(scale, shape)
    return max(0.0, value)

@dataclass
# Stores time weighted averages so average queue size and resouce utilisation can be calculated.
class TimeWeightedRecord:
    times: list[float] = field(default_factory=lambda: [0.0])
    values: list[float] = field(default_factory=lambda: [0.0])
    
    def record(self, time: float, value: float) -> None:
        if time < self.times[-1]:
            raise ValueError("Time must be positive.")
        
        self.times.append(time)
        self.values.append(value)
        
    def time_average(self, end_time: float, start_time: float = 0.0) -> float:
        
        if end_time <= start_time:
            return 0.0
        
        total_area = 0.0
        
        for i in range(len(self.times) - 1):
            interval_start = self.times[i]
            interval_end = self.times[i + 1]
            value = self.values[i]
            
            overlap_start = max(interval_start, start_time)
            overlap_end = min(interval_end, end_time)
            
            if overlap_start < overlap_end:
                total_area += value * (overlap_end - overlap_start)
                
        final_time = self.times[-1]
        final_value = self.values[-1]
        overlap_start = max(final_time, start_time)
        
        if end_time > overlap_start:
            total_area += final_value * (end_time - overlap_start)
            
        return total_area / (end_time - start_time)
    
# Extends SimPy Resource to record queue lengths and busy resource counts over time.
class MonitoredResource(simpy.Resource):
    def __init__(self, env: simpy.Environment, capacity: int, name: str):
        super().__init__(env, capacity=capacity)
        self.env = env
        self.name = name
        self.queue_monitor = TimeWeightedRecord()
        self.busy_monitor = TimeWeightedRecord()
        
    def _record_state(self) -> None:
        self.queue_monitor.record(self.env.now, len(self.queue))
        self.busy_monitor.record(self.env.now, self.count)
        
    def request(self, *args, **kwargs) -> simpy.events.Request:
        self._record_state()
        req = super().request(*args, **kwargs)
        self._record_state()
        
        def _on_granted(event) -> None:
            self._record_state()
        
        req.callbacks.append(_on_granted)
        
        return req
    
    def release(self, req: simpy.events.Request) -> simpy.events.Release:
        self._record_state()
        rel = super().release(req)
        
        self._record_state()
        
        return rel
    
@dataclass
#Stores the main output metrics returned by the Full A&E simulation run.
class FullAEModelResults:
    patients_completed: int
    
    mean_wait_registration: float
    mean_wait_triage: float
    mean_wait_consultation: float
    mean_wait_tests: float
    mean_wait_treatment: float
    mean_wait_review: float
    
    mean_total_wait: float
    mean_response_time: float
    mean_los: float
    
    avg_queue_registration: float
    avg_queue_triage: float
    avg_queue_consultation: float
    avg_queue_tests: float
    avg_queue_treatment: float
    
    utilisation_clerks: float
    utilisation_nurses: float
    utilisation_doctors: float
    utilisation_test_units: float
    utilisation_treatment_bays: float
    
    n_discharged: int
    n_tests: int
    n_treatments: int
    n_admitted: int
    
# Full A&E Simulation Model.
# Creates the SimPy environment, resources, random streams, patient counters, and output lists.
class FullAEModel:
    def __init__(self, params: FullAEParams):
        self.params = params
        self.env = simpy.Environment()
        #self.rng = random.Random(self.params.random_seed)
        # Seperate random streamts are used for arrivals, services, routing, and downtime to improve reproducibility and keep different stochastic processes independent.
        self.arrival_rng = random.Random(self.params.random_seed)
        self.service_rng = random.Random(self.params.random_seed + 1)
        self.routing_rng = random.Random(self.params.random_seed + 2)
        self.downtime_rng = random.Random(self.params.random_seed + 3)
        
        # Staff and equipment resources used by the Full A&E pathway.
        self.clerks = MonitoredResource(self.env, capacity=self.params.n_clerks, name="Clerks")
        self.nurses = MonitoredResource(self.env, capacity=self.params.n_nurses, name="Nurses")
        self.doctors = MonitoredResource(self.env, capacity=self.params.n_doctors, name="Doctors")
        self.test_units = MonitoredResource(self.env, capacity=self.params.n_test_units, name="Test Units")
        self.treatment_bays = MonitoredResource(self.env, capacity=self.params.n_treatment_bays, name="Treatment Bays")
        
        self.patient_id = 0
        self.patients_completed = 0
        
        # Lists used to record patient level waiting time and performance outputs.
        self.wait_registration: list[float] = []
        self.wait_triage: list[float] = []
        self.wait_consultation: list[float] = []
        self.wait_tests: list[float] = []
        self.wait_treatment: list[float] = []
        self.wait_review: list[float] = []
        
        self.total_wait: list[float] = []
        self.response_time: list[float] = []
        self.length_of_stay: list[float] = []
        
        # Pathway outcome counters.
        self.n_discharged = 0
        self.n_tests = 0
        self.n_treatments = 0
        self.n_admitted = 0
        
    def _sample_interarrival_time(self) -> float:
        return sample_exponential_shift(self.arrival_rng, mean=self.params.interarrival_time, shift=self.params.interarrival_shift)
    
    def _sample_registration_time(self) -> float:
        return sample_gamma(self.service_rng, shape=self.params.registration_shape, scale=self.params.registration_scale, shift=self.params.registration_shift)
    
    def _sample_triage_time(self) -> float:
        return sample_exponential_shift(self.service_rng, mean=self.params.triage_time, shift=self.params.triage_shift)
    
    def _sample_consultation_time(self) -> float:
        return sample_weibull(self.service_rng, scale=self.params.consultation_scale, shape=self.params.consultation_shape)
    
    def _sample_test_time(self) -> float:
        return sample_exponential_shift(self.service_rng, mean=self.params.test_time, shift=self.params.test_shift)

    def _sample_treatment_time(self) -> float:
        return sample_weibull(self.service_rng, scale=self.params.treatment_scale, shape=self.params.treatment_shape, shift=self.params.treatment_shift)
    
    def _sample_review_time(self) -> float:
        return sample_exponential(self.service_rng, self.params.mean_review_time)
        
    # Starts arrivals and downtime processes, and runs the simulation.
    def run(self) -> FullAEModelResults:
        self.env.process(self.arrival_process())
        
        self._start_downtime_processes()
        
        self.env.run(until=self.params.run_time)
        
        return self._build_results()
    
    # Generates patients over time using sampled interarrival times.
    def arrival_process(self) -> simpy.events.Event:
        
        while True:
            self.patient_id += 1
            patient_id = self.patient_id
            self.env.process(self.patient_process(patient_id))
            
            #interarrival_time = sample_exponential(self.rng, self.params.mean_interarrival_time)
            interarrival_time = self._sample_interarrival_time
            yield self.env.timeout(interarrival_time())
            
    # Defines the full patient pathway through registraton, triage, consulation, testing, treatment, review, discharge, and admission.
    def patient_process(self, patient_id: int) -> simpy.events.Event:
        arrival_time = self.env.now
        
        # Registration - Record time entering the queue, then request the required resource.
        reg_queue_enter = self.env.now
        with self.clerks.request() as req:
            yield req
            reg_start = self.env.now
            reg_wait = reg_start - reg_queue_enter
            #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_registration_time))
            yield self.env.timeout(self._sample_registration_time())
            
        # Triage
        triage_queue_enter = self.env.now
        with self.nurses.request() as req:
            yield req
            triage_start = self.env.now
            triage_wait = triage_start - triage_queue_enter
            #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_triage_time))
            yield self.env.timeout(self._sample_triage_time())
            
        # Consultation
        consult_queue_enter = self.env.now
        with self.doctors.request() as req:
            yield req
            consult_start = self.env.now
            consult_wait = consult_start - consult_queue_enter
            #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_consultation_time))
            yield self.env.timeout(self._sample_consultation_time())
            
        total_wait = reg_wait + triage_wait + consult_wait
        test_wait = 0.0
        treatment_wait = 0.0
        review_wait = 0.0
        
        # Route the patient afer consulation based on configured probabilities.
        outcome = self._route_after_consult()
        
        if outcome == "discharge":
            final_status = "discharged"
            
        elif outcome == "admit":
            final_status = "admitted"
            
        elif outcome == "tests":
            self.n_tests += 1
            
            test_queue_enter = self.env.now
            with self.test_units.request() as req:
                yield req
                test_start = self.env.now
                test_wait = test_start - test_queue_enter
                #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_test_time))
                yield self.env.timeout(self._sample_test_time())
                
            review_queue_enter = self.env.now
            with self.doctors.request() as req:
                yield req
                review_start = self.env.now
                review_wait = review_start - review_queue_enter
                #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_review_time))
                yield self.env.timeout(self._sample_review_time())
                
            total_wait += test_wait + review_wait
            outcome_after_tests = self._route_after_tests()
            
            if outcome_after_tests == "discharge":
                final_status = "discharged"
                
            elif outcome_after_tests == "admit":
                final_status = "admitted"
                
            elif outcome_after_tests == "treatment":
                self.n_treatments += 1
                
                treatment_queue_enter = self.env.now
                with self.treatment_bays.request() as req:
                    yield req
                    treatment_start = self.env.now
                    treatment_wait = treatment_start - treatment_queue_enter
                    #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_treatment_time))
                    yield self.env.timeout(self._sample_treatment_time())
                    
                review_queue_enter = self.env.now
                with self.doctors.request() as req:
                    yield req
                    second_review_start = self.env.now
                    second_review_wait = second_review_start - review_queue_enter
                    review_wait += second_review_wait
                    #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_review_time))
                    yield self.env.timeout(self._sample_review_time())
                    
                total_wait += treatment_wait + second_review_wait
                final_status = self._route_after_treatment()
                
        elif outcome == "treatment":
            self.n_treatments += 1
            
            treatment_queue_enter = self.env.now
            with self.treatment_bays.request() as req:
                yield req
                treatment_start = self.env.now
                treatment_wait = treatment_start - treatment_queue_enter
                #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_treatment_time))
                yield self.env.timeout(self._sample_treatment_time())
                
            review_queue_enter = self.env.now
            with self.doctors.request() as req:
                yield req
                review_start = self.env.now
                review_wait = review_start - review_queue_enter
                #yield self.env.timeout(sample_exponential(self.rng, self.params.mean_review_time))
                yield self.env.timeout(self._sample_review_time())
                
            total_wait += treatment_wait + review_wait
            final_status = self._route_after_treatment()
            
        else:
            final_status = "discharged"
            
        departure_time = self.env.now
        
        # Only record completed patients after the warmup period.
        if arrival_time >= self.params.warmup_time:
        #if departure_time >= self.params.warmup_time:
            self.patients_completed += 1
            
            if final_status == "discharged":
                self.n_discharged += 1
            elif final_status == "admitted":
                self.n_admitted += 1
                
            response_time = triage_start - arrival_time
            los = departure_time - arrival_time
            
            self.wait_registration.append(reg_wait)
            self.wait_triage.append(triage_wait)
            self.wait_consultation.append(consult_wait)
            self.wait_tests.append(test_wait)
            self.wait_treatment.append(treatment_wait)
            self.wait_review.append(review_wait)
            
            self.total_wait.append(total_wait)
            self.response_time.append(response_time)
            self.length_of_stay.append(los)
    
    # Route patients after consultation based on configured probabilities.
    def _route_after_consult(self) -> str:
        thais = self.routing_rng.random()
        p1 = self.params.p_discharge_after_consult
        p2 = p1 + self.params.p_tests_after_consult
        p3 = p2 + self.params.p_treatment_after_consult
        
        if thais < p1:
            return "discharge"
        elif thais < p2:
            return "tests"
        elif thais < p3:
            return "treatment"
        else:
            return "admit"
        
    # Route patients after testing based on configured probabilities.
    def _route_after_tests(self) -> str:
        thais = self.routing_rng.random()
        p1 = self.params.p_discharge_after_tests
        p2 = p1 + self.params.p_treatment_after_tests
        
        if thais < p1:
            return "discharge"
        elif thais < p2:
            return "treatment"
        else:
            return "admit"
        
    # Route patients after treatment based on configured probabilities.
    def _route_after_treatment(self) -> str:
        thais = self.routing_rng.random()
        p1 = self.params.p_discharge_after_treatment
        
        if thais < p1:
            return "discharged"
        else:
            return "admitted"
        
    # Start downtime process for any resources with downtime enabled.
    def _start_downtime_processes(self) -> None:
        if self.params.enable_clerk_downtime:
            self.env.process(
                resource_downtime_process(
                    env=self.env,
                    rng=self.downtime_rng,
                    resource=self.clerks,
                    downtime_interval=self.params.clerk_downtime_interval,
                    downtime_duration=self.params.clerk_downtime_duration,
                    name="Clerk Downtime"
                )
            )
            
        if self.params.enable_nurse_downtime:
            self.env.process(
                resource_downtime_process(
                    env=self.env,
                    rng=self.downtime_rng,
                    resource=self.nurses,
                    downtime_interval=self.params.nurse_downtime_interval,
                    downtime_duration=self.params.nurse_downtime_duration,
                    name="Nurse Downtime",
                )
            )
            
        if self.params.enable_doctor_downtime:
            self.env.process(
                resource_downtime_process(
                    env=self.env,
                    rng=self.downtime_rng,
                    resource=self.doctors,
                    downtime_interval=self.params.doctor_downtime_interval,
                    downtime_duration=self.params.doctor_downtime_duration,
                    name="Doctor Downtime"
                )
            )
            
        if self.params.enable_test_unit_downtime:
            self.env.process(
                resource_downtime_process(
                    env=self.env,
                    rng=self.downtime_rng,
                    resource=self.test_units,
                    downtime_interval=self.params.test_unit_downtime_interval,
                    downtime_duration=self.params.test_unit_downtime_duration,
                    name="Test Unit Downtime"
                )
            )
            
        if self.params.enable_treatment_bay_downtime:
            self.env.process(
                resource_downtime_process(
                    env=self.env,
                    rng=self.downtime_rng,
                    resource=self.treatment_bays,
                    downtime_interval=self.params.treatment_bay_downtime_interval,
                    downtime_duration=self.params.treatment_bay_downtime_duration,
                    name="Treatment Bay Downtime"
                )
            )
            
    # Builds the final results object from records outputs.
    def _build_results(self) -> FullAEModelResults:
        start = self.params.warmup_time
        end = self.params.run_time
        
        return FullAEModelResults(
            patients_completed=self.patients_completed,
            
            mean_wait_registration=self._mean(self.wait_registration),
            mean_wait_triage=self._mean(self.wait_triage),
            mean_wait_consultation=self._mean(self.wait_consultation),
            mean_wait_tests=self._mean(self.wait_tests),
            mean_wait_treatment=self._mean(self.wait_treatment),
            mean_wait_review=self._mean(self.wait_review),
            
            mean_total_wait=self._mean(self.total_wait),
            mean_response_time=self._mean(self.response_time),
            mean_los=self._mean(self.length_of_stay),
            
            avg_queue_registration=self.clerks.queue_monitor.time_average(end, start),
            avg_queue_triage=self.nurses.queue_monitor.time_average(end, start),
            avg_queue_consultation=self.doctors.queue_monitor.time_average(end, start),
            avg_queue_tests=self.test_units.queue_monitor.time_average(end, start),
            avg_queue_treatment=self.treatment_bays.queue_monitor.time_average(end, start),
            
            utilisation_clerks=self._resource_utilisation(self.clerks, start, end),
            utilisation_nurses=self._resource_utilisation(self.nurses, start, end),
            utilisation_doctors=self._resource_utilisation(self.doctors, start, end), 
            utilisation_test_units=self._resource_utilisation(self.test_units, start, end),
            utilisation_treatment_bays=self._resource_utilisation(self.treatment_bays, start, end),
            
            n_discharged=self.n_discharged,
            n_tests=self.n_tests,
            n_treatments=self.n_treatments,
            n_admitted=self.n_admitted
        )
        
    @staticmethod
    # Returns the mean of a list, or 0 if list is empty.
    def _mean(values: list[float]) -> float:
        return sum(values) / len(values) if values else 0.0
    
    @staticmethod
    # Calculates resource utilisation as average busy resource count divided by capacity.
    def _resource_utilisation(resource: MonitoredResource, start_time: float, end_time: float) -> float:
        
        if resource.capacity <= 0 or end_time <= start_time:
            return 0.0
        
        avg_busy = resource.busy_monitor.time_average(end_time, start_time)
        utilisation = avg_busy / resource.capacity
        
        return max(0.0, min(1.0, utilisation))
    
# Function used by the experiment logic and UI to run a single replication of the Full A&E model.
def single_run(params: FullAEParams) -> dict[str, Any]:

    model = FullAEModel(params)
    results = model.run()
    return {
        "patients_completed": results.patients_completed,
        
        "mean_wait_registration": results.mean_wait_registration,
        "mean_wait_triage": results.mean_wait_triage,
        "mean_wait_consultation": results.mean_wait_consultation,
        "mean_wait_tests": results.mean_wait_tests,
        "mean_wait_treatment": results.mean_wait_treatment,
        "mean_wait_review": results.mean_wait_review,
        
        "mean_total_wait": results.mean_total_wait,
        "mean_response_time": results.mean_response_time,
        "mean_los": results.mean_los,
        
        "avg_queue_registration": results.avg_queue_registration,
        "avg_queue_triage": results.avg_queue_triage,
        "avg_queue_consultation": results.avg_queue_consultation,
        "avg_queue_tests": results.avg_queue_tests,
        "avg_queue_treatment": results.avg_queue_treatment,
        
        "utilisation_clerks": results.utilisation_clerks,
        "utilisation_nurses": results.utilisation_nurses,
        "utilisation_doctors": results.utilisation_doctors,
        "utilisation_test_units": results.utilisation_test_units,
        "utilisation_treatment_bays": results.utilisation_treatment_bays,
        
        "n_discharged": results.n_discharged,
        "n_tests": results.n_tests,
        "n_treatments": results.n_treatments,
        "n_admitted": results.n_admitted
    }
    
        