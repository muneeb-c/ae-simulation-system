from __future__ import annotations

import streamlit as st
import pandas as pd

from ae_sim.common.experiments import multiple_replications, summarise_replications_with_ci

from ae_sim.models.full_ae.model import single_run
from ae_sim.models.full_ae.params import FullAEParams

def main() -> None:
    st.set_page_config(page_title="A&E Simulation", layout="wide")
    
    st.title("Full A&E Simulation")
    st.markdown("This model")
    
    st.sidebar.header("Simulation Parameters")
    
    st.sidebar.subheader("Run Control Parameters")
    run_time = st.sidebar.number_input("Run Time (minutes)", value=480.0, min_value=1.0, step=10.0)
    warmup_time = st.sidebar.number_input("Warm Up Time (minutes)", value=0.0, min_value=0.0, step=10.0)
    random_seed = st.sidebar.number_input("Random Seed", value=42, step=1)
    n_reps = st.sidebar.number_input("Number of Replications", value=10, min_value=1, step=1)
    
    st.sidebar.subheader("Arrival Parameters")
    mean_interarrival_time = st.sidebar.number_input("Mean Interarrival Time (minutes)", value=6.0, min_value=0.1, step=0.1)
    
    st.sidebar.subheader("Capacity Parameters")
    n_clerks = st.sidebar.number_input("Number of Clerks", value=1, min_value=1, step=1)
    n_nurses = st.sidebar.number_input("Number of Nurses", value=2, min_value=1, step=1)
    n_doctors = st.sidebar.number_input("Number of Doctors", value=2, min_value=1, step=1)
    n_test_units = st.sidebar.number_input("Number of Test Units", value=1, min_value=0, step=1)
    n_treatment_bays = st.sidebar.number_input("Number of Treatment Bays", value=2, min_value=0, step=1)
    
    st.sidebar.subheader("Service Time Parameters")
    mean_registration_time = st.sidebar.number_input("Mean Registration Time (minutes)", value=3.0, min_value=0.1, step=0.1)
    mean_triage_time = st.sidebar.number_input("Mean Triage Time (minutes)", value=6.0, min_value=0.1, step=0.1)
    mean_consultation_time = st.sidebar.number_input("Mean Consultation Time (minutes)", value=12.0, min_value=0.1, step=0.1)
    mean_test_time = st.sidebar.number_input("Mean Test Time (minutes)", value=20.0, min_value=0.1, step=0.1)
    mean_treatment_time = st.sidebar.number_input("Mean Treatment Time (minutes)", value=25.0, min_value=0.1, step=0.1)
    mean_review_time = st.sidebar.number_input("Mean Review Time (minutes)", value=8.0, min_value=0.1, step=0.1)
    
    st.sidebar.subheader("Routing Parameters")
    
    st.sidebar.markdown("Routing after Consultation:")
    p_discharge_after_consult = st.sidebar.number_input("P(Discharge after Consultation)", value=0.5, min_value=0.0, max_value=1.0, step=0.05)
    p_tests_after_consult = st.sidebar.number_input("P(Tests after Consultation)", value=0.3, min_value=0.0, max_value=1.0, step=0.05)
    p_treatment_after_consult = st.sidebar.number_input("P(Treatment after Consultation)", value=0.15, min_value=0.0, max_value=1.0, step=0.05)
    p_admit_after_consult = st.sidebar.number_input("P(Admit after Consultation)", value=0.05, min_value=0.0, max_value=1.0, step=0.05)
    
    st.sidebar.markdown("Routing after Tests:")
    p_discharge_after_tests = st.sidebar.number_input("P(Discharge after Tests)", value=0.70, min_value=0.0, max_value=1.0, step=0.05)
    p_treatment_after_tests = st.sidebar.number_input("P(Treatment after Tests)", value=0.20, min_value=0.0, max_value=1.0, step=0.05)
    p_admit_after_tests = st.sidebar.number_input("P(Admit after Tests)", value=0.10, min_value=0.0, max_value=1.0, step=0.05)
    
    st.sidebar.markdown("Routing after Treatment:")
    p_discharge_after_treatment = st.sidebar.number_input("P(Discharge after Treatment)", value=0.85, min_value=0.0, max_value=1.0, step=0.05)
    p_admit_after_treatment = st.sidebar.number_input("P(Admit after Treatment)", value=0.15, min_value=0.0, max_value=1.0, step=0.05)  
    
    st.sidebar.subheader("Downtime Parameters")
    enable_clerk_downtime = st.sidebar.checkbox("Enable Clerk Downtime", value=False)
    clerk_downtime_interval = st.sidebar.number_input("Clerk Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_clerk_downtime)
    clerk_downtime_duration = st.sidebar.number_input("Clerk Downtime Duration (minutes)", value=15.0, min_value=1.0, step=10.0, disabled=not enable_clerk_downtime)

    enable_nurse_downtime = st.sidebar.checkbox("Enable Nurse Downtime", value=False)
    nurse_downtime_interval = st.sidebar.number_input("Nurse Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_nurse_downtime)
    nurse_downtime_duration = st.sidebar.number_input("Nurse Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_nurse_downtime)

    enable_doctor_downtime = st.sidebar.checkbox("Enable Doctor Downtime", value=False)
    doctor_downtime_interval = st.sidebar.number_input("Doctor Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_doctor_downtime)
    doctor_downtime_duration = st.sidebar.number_input("Doctor Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_doctor_downtime)
    
    enable_test_unit_downtime = st.sidebar.checkbox("Enable Test Unit Downtime", value=False)
    test_unit_downtime_interval = st.sidebar.number_input("Test Unit Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_test_unit_downtime)
    test_unit_downtime_duration = st.sidebar.number_input("Test Unit Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_test_unit_downtime)
    
    enable_treatment_bay_downtime = st.sidebar.checkbox("Enable Treatment Bay Downtime", value=False)
    treatment_bay_downtime_interval = st.sidebar.number_input("Treatment Bay Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_treatment_bay_downtime)
    treatment_bay_downtime_duration = st.sidebar.number_input("Treatment Bay Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_treatment_bay_downtime)
    
    st.sidebar.markdown("Run Mode")
    run_mode = st.sidebar.radio("Select Run Mode", options=["Single Run", "Multiple Replications"], index=1)
    
    compararison_mode = st.sidebar.checkbox("Enable Baseline Comparison (No Downtime)", value=False, disabled=(run_mode != "Multiple Replications") or not (enable_clerk_downtime or enable_nurse_downtime or enable_doctor_downtime or enable_test_unit_downtime or enable_treatment_bay_downtime))
        
    if run_mode != "Multiple Replications":
        compararison_mode = False
        
    try:
        params = FullAEParams(
            run_time=float(run_time),
            warmup_time=float(warmup_time),
            random_seed=int(random_seed),
            n_reps=int(n_reps),
            mean_interarrival_time=float(mean_interarrival_time),
            
            n_clerks=int(n_clerks),
            n_nurses=int(n_nurses),
            n_doctors=int(n_doctors),
            n_test_units=int(n_test_units),
            n_treatment_bays=int(n_treatment_bays),
            
            mean_registration_time=float(mean_registration_time),
            mean_triage_time=float(mean_triage_time),
            mean_consultation_time=float(mean_consultation_time),
            mean_test_time=float(mean_test_time),
            mean_treatment_time=float(mean_treatment_time),
            mean_review_time=float(mean_review_time),
            
            p_discharge_after_consult=float(p_discharge_after_consult),
            p_tests_after_consult=float(p_tests_after_consult),
            p_treatment_after_consult=float(p_treatment_after_consult),
            p_admit_after_consult=float(p_admit_after_consult),
            
            p_discharge_after_tests=float(p_discharge_after_tests),
            p_treatment_after_tests=float(p_treatment_after_tests),
            p_admit_after_tests=float(p_admit_after_tests),
            
            p_discharge_after_treatment=float(p_discharge_after_treatment),
            p_admit_after_treatment=float(p_admit_after_treatment),
            
            enable_clerk_downtime=bool(enable_clerk_downtime),
            clerk_downtime_interval=float(clerk_downtime_interval),
            clerk_downtime_duration=float(clerk_downtime_duration),
            
            enable_nurse_downtime=bool(enable_nurse_downtime),
            nurse_downtime_interval=float(nurse_downtime_interval),
            nurse_downtime_duration=float(nurse_downtime_duration),
            
            enable_doctor_downtime=bool(enable_doctor_downtime),
            doctor_downtime_interval=float(doctor_downtime_interval),
            doctor_downtime_duration=float(doctor_downtime_duration),
            
            enable_test_unit_downtime=bool(enable_test_unit_downtime),
            test_unit_downtime_interval=float(test_unit_downtime_interval),
            test_unit_downtime_duration=float(test_unit_downtime_duration),
            
            enable_treatment_bay_downtime=bool(enable_treatment_bay_downtime),
            treatment_bay_downtime_interval=float(treatment_bay_downtime_interval),
            treatment_bay_downtime_duration=float(treatment_bay_downtime_duration)
        )
    except ValueError as e:
        st.error(f"Invalid parameter configuration: {e}")
        st.stop()
        
    run_button = st.button("Run Simulation")
    
    if not run_button:
        st.info("Configure parameters and click 'Run Simulation' to start.")
        return
    
    with st.spinner("Running Simulation..."):
        if run_mode == "Single Run":
            results = single_run(params)
            show_single_run_results(results)
        else:
            replication_results = multiple_replications(single_run, params)
            summary = summarise_replications_with_ci(replication_results)
            show_replication_summary(summary)
            show_raw_replication_results(replication_results)
            
            if compararison_mode:
                baseline_params = build_no_downtime_baseline(params)
                baseline_results = multiple_replications(single_run, baseline_params)
                baseline_summary = summarise_replications_with_ci(baseline_results)
                show_replication_summary(baseline_summary)
                show_comparison(baseline_summary, summary)
                

def show_single_run_results(results: dict[str, float]) -> None:
    st.subheader("Single Run Results")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Patients Completed", f"{results['patients_completed']:.0f}")
    col2.metric("Mean Total Wait (minutes)", f"{results['mean_total_wait']:.2f}")
    col3.metric("Mean Response Time (minutes)", f"{results['mean_response_time']:.2f}")
    
    st.markdown("### Waiting Times")
    w1, w2, w3, w4, w5, w6 = st.columns(6)
    w1.metric("Registration Wait (minutes)", f"{results['mean_wait_registration']:.2f}")
    w2.metric("Triage Wait (minutes)", f"{results['mean_wait_triage']:.2f}")
    w3.metric("Consultation Wait (minutes)", f"{results['mean_wait_consultation']:.2f}")
    w4.metric("Test Wait (minutes)", f"{results['mean_wait_tests']:.2f}")
    w5.metric("Treatment Wait (minutes)", f"{results['mean_wait_treatment']:.2f}")
    w6.metric("Review Wait (minutes)", f"{results['mean_wait_review']:.2f}")
    
    st.metric("Response Time (minutes)", f"{results['mean_response_time']:.2f}")
    
    st.markdown("### Average Queue Sizes")
    q1, q2, q3, q4, q5 = st.columns(5)
    q1.metric("Registration Queue", f"{results['avg_queue_registration']:.2f}")
    q2.metric("Triage Queue", f"{results['avg_queue_triage']:.2f}")
    q3.metric("Consultation Queue", f"{results['avg_queue_consultation']:.2f}")
    q4.metric("Test Queue", f"{results['avg_queue_tests']:.2f}")
    q5.metric("Treatment Queue", f"{results['avg_queue_treatment']:.2f}")
    
    st.markdown("### Resource Utilisation")
    u1, u2, u3, u4, u5 = st.columns(5)
    u1.metric("Clerk Utilisation", f"{results['utilisation_clerks']:.2%}")
    u2.metric("Nurse Utilisation", f"{results['utilisation_nurses']:.2%}")
    u3.metric("Doctor Utilisation", f"{results['utilisation_doctors']:.2%}")
    u4.metric("Test Unit Utilisation", f"{results['utilisation_test_units']:.2%}")
    u5.metric("Treatment Bay Utilisation", f"{results['utilisation_treatment_bays']:.2%}")
    
    st.markdown("### Patient Outcomes")
    o1, o2, o3, o4 = st.columns(4)
    o1.metric("Discharged", f"{results['n_discharged']:.0f}")
    o2.metric("Tests", f"{results['n_tests']:.0f}")
    o3.metric("Treatments", f"{results['n_treatments']:.0f}")
    o4.metric("Admitted", f"{results['n_admitted']:.0f}")
    
    with st.expander("Show Raw Results"):
        st.json(results)
        
def show_replication_summary(summary: dict[str, dict[str, float]]) -> None:
    st.subheader("Replication Summary")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Patients Completed (mean)", f"{summary['patients_completed']['mean']:.2f}")
    col2.metric("Mean Total Wait (mean)", f"{summary['mean_total_wait']['mean']:.2f}")
    col3.metric("Mean Response Time (mean)", f"{summary['mean_response_time']['mean']:.2f}")
    
    st.markdown("### Waiting Times (mean)")
    w1, w2, w3, w4, w5, w6 = st.columns(6)
    w1.metric("Registration Wait", f"{summary['mean_wait_registration']['mean']:.2f}")
    w2.metric("Triage Wait", f"{summary['mean_wait_triage']['mean']:.2f}")
    w3.metric("Consultation Wait", f"{summary['mean_wait_consultation']['mean']:.2f}")
    w4.metric("Test Wait", f"{summary['mean_wait_tests']['mean']:.2f}")
    w5.metric("Treatment Wait", f"{summary['mean_wait_treatment']['mean']:.2f}")
    w6.metric("Review Wait", f"{summary['mean_wait_review']['mean']:.2f}")

    st.metric("Response Time (mean)", f"{summary['mean_response_time']['mean']:.2f}")
    
    st.markdown("### Average Queue Sizes (mean)")
    q1, q2, q3, q4, q5 = st.columns(5)
    q1.metric("Registration Queue", f"{summary['avg_queue_registration']['mean']:.2f}")
    q2.metric("Triage Queue", f"{summary['avg_queue_triage']['mean']:.2f}")
    q3.metric("Consultation Queue", f"{summary['avg_queue_consultation']['mean']:.2f}")
    q4.metric("Test Queue", f"{summary['avg_queue_tests']['mean']:.2f}")
    q5.metric("Treatment Queue", f"{summary['avg_queue_treatment']['mean']:.2f}")

    st.markdown("### Resource Utilisation (mean)")
    u1, u2, u3, u4, u5 = st.columns(5)
    u1.metric("Clerk Utilisation", f"{summary['utilisation_clerks']['mean']:.2%}")
    u2.metric("Nurse Utilisation", f"{summary['utilisation_nurses']['mean']:.2%}")
    u3.metric("Doctor Utilisation", f"{summary['utilisation_doctors']['mean']:.2%}")
    u4.metric("Test Unit Utilisation", f"{summary['utilisation_test_units']['mean']:.2%}")
    u5.metric("Treatment Bay Utilisation", f"{summary['utilisation_treatment_bays']['mean']:.2%}")
    
    st.markdown("### Patient Outcomes (mean)")
    o1, o2, o3, o4 = st.columns(4)
    o1.metric("Discharged", f"{summary['n_discharged']['mean']:.0f}")
    o2.metric("Tests", f"{summary['n_tests']['mean']:.0f}")
    o3.metric("Treatments", f"{summary['n_treatments']['mean']:.0f}")
    o4.metric("Admitted", f"{summary['n_admitted']['mean']:.0f}")

    st.markdown("### Confidence Intervals")
    st.write(f"Mean Total Wait CI: ({summary['mean_total_wait']['ci_low']:.2f}, {summary['mean_total_wait']['ci_high']:.2f})")
    st.write(f"Mean Length of Stay CI: ({summary['mean_los']['ci_low']:.2f}, {summary['mean_los']['ci_high']:.2f})")
    st.write(f"Patients Completed CI: ({summary['patients_completed']['ci_low']:.2f}, {summary['patients_completed']['ci_high']:.2f})")
    
    with st.expander("Show Detailed Summary"):
        st.json(summary)
        
def show_raw_replication_results(replication_results: list[dict[str, float]]) -> None:
    st.markdown("### Individual Replication Results")
    with st.expander("Show Raw Replication Results"):
        st.write(replication_results) 
        
def downtime_enabled(params: FullAEParams) -> bool:
    return (
        params.enable_clerk_downtime or
        params.enable_nurse_downtime or
        params.enable_doctor_downtime or
        params.enable_test_unit_downtime or
        params.enable_treatment_bay_downtime
    )
    
def build_no_downtime_baseline(params: FullAEParams) -> FullAEParams:
    data = params.to_dict()
    data["enable_clerk_downtime"] = False
    data["enable_nurse_downtime"] = False   
    data["enable_doctor_downtime"] = False
    data["enable_test_unit_downtime"] = False
    data["enable_treatment_bay_downtime"] = False
    return FullAEParams(**data)

def build_comparison(baseline_params: dict[str, dict[str, float]], downtime_params: dict[str, dict[str, float]]) -> list[dict[str, float | str]]:
    metrics = [
        "patients_completed",
        
        "mean_wait_registration",
        "mean_wait_triage",
        "mean_wait_consultation",
        "mean_wait_tests",
        "mean_wait_treatment",
        "mean_wait_review",
        
        "mean_total_wait",
        "mean_response_time",
        "mean_los",
        
        "avg_queue_registration",
        "avg_queue_triage",
        "avg_queue_consultation",
        "avg_queue_tests",
        "avg_queue_treatment",
        
        "utilisation_clerks",
        "utilisation_nurses",
        "utilisation_doctors",
        "utilisation_test_units",
        "utilisation_treatment_bays",
        
        "n_discharged",
        "n_tests",
        "n_treatments",
        "n_admitted"
    ]
    
    rows = []
    for metric in metrics:
        baseline_mean = baseline_params[metric]["mean"]
        downtime_mean = downtime_params[metric]["mean"]
        change = downtime_mean - baseline_mean
        
        percent_change = 0.0
        if baseline_mean != 0:
            percent_change = (change / baseline_mean) * 100
            
        rows.append({
            "Metric": metric,
            "Baseline Mean": baseline_mean,
            "Downtime Mean": downtime_mean,
            "Change": change,
            "Percent Change": percent_change
        })        
        
    return rows

def show_comparison(baseline_summary: dict[str, dict[str, float]], downtime_summary: dict[str, dict[str, float]]) -> None:
    st.subheader("Baseline vs Downtime Comparison")
    
    comparison_data = build_comparison(baseline_summary, downtime_summary)
    st.dataframe(comparison_data, use_container_width=True)
    
    st.markdown("### Key KPI Comparison")
    
    chart_rows = [
        {
            "Metric": "Patients Completed",
            "Baseline": baseline_summary["patients_completed"]["mean"],
            "Downtime": downtime_summary["patients_completed"]["mean"]
        },
        {
            "Metric": "Mean Registration Wait",
            "Baseline": baseline_summary["mean_wait_registration"]["mean"],
            "Downtime": downtime_summary["mean_wait_registration"]["mean"]
        },
        {
            "Metric": "Mean Triage Wait",
            "Baseline": baseline_summary["mean_wait_triage"]["mean"],
            "Downtime": downtime_summary["mean_wait_triage"]["mean"]
        },
        {
            "Metric": "Mean Consultation Wait",
            "Baseline": baseline_summary["mean_wait_consultation"]["mean"],
            "Downtime": downtime_summary["mean_wait_consultation"]["mean"]
        },
        {
            "Metric": "Mean Test Wait",
            "Baseline": baseline_summary["mean_wait_tests"]["mean"],
            "Downtime": downtime_summary["mean_wait_tests"]["mean"]
        },
        {
            "Metric": "Mean Treatment Wait",
            "Baseline": baseline_summary["mean_wait_treatment"]["mean"],
            "Downtime": downtime_summary["mean_wait_treatment"]["mean"]
        },
        {
            "Metric": "Mean Review Wait",
            "Baseline": baseline_summary["mean_wait_review"]["mean"],
            "Downtime": downtime_summary["mean_wait_review"]["mean"]
        },
        {
            "Metric": "Mean Total Wait",
            "Baseline": baseline_summary["mean_total_wait"]["mean"],
            "Downtime": downtime_summary["mean_total_wait"]["mean"]
        },
        {
            "Metric": "Mean Response Time",
            "Baseline": baseline_summary["mean_response_time"]["mean"],
            "Downtime": downtime_summary["mean_response_time"]["mean"]
        },
        {
            "Metric": "Mean Length of Stay",
            "Baseline": baseline_summary["mean_los"]["mean"],
            "Downtime": downtime_summary["mean_los"]["mean"]
        }
    ]
    
    chart_df = pd.DataFrame(chart_rows).set_index("Metric")
    st.bar_chart(chart_df)
    
if __name__ == "__main__":
    main()