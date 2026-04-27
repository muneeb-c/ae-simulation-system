from __future__ import annotations

import streamlit as st

from ae_sim.common.experiments import multiple_replications, summarise_replications_with_ci
from ae_sim.models.full_ae.model import single_run
from ae_sim.models.full_ae.params import FullAEParams
from .shared_ui import show_raw_replication_results, show_comparison_table, show_comparison_chart, show_metric_chart, show_ci_chart, show_kpi_cards, show_kpi_comparison_cards, summary_download, download_dict

# Streamlit UI for the Full A&E model.
# Handles parameter inputl, simlulation execution, result display, comparison mode, and result export.

# Renders the Full A&E interface and controls the selected run mode.
def render_full_ae_model() -> None:
    st.markdown("## Full A&E Model")
    st.caption("A more detailed A&E patient flow model including registration, triage, consultation, tests, treatment, review, and exit with branching pathways and additional resources for experimentation.")
    
    run_mode = st.sidebar.radio("Select Run Mode", options=["Single Run", "Multiple Replications"], index=1, key="full_run_mode")
    
    params = build_params()
    downtime_on = downtime_enabled(params)
    
    # Comparison mode is only available for multiple replications when downtime is enabled.
    comparison_mode = st.sidebar.checkbox("Enable Baseline Comparison (for downtime experimentation)", value=False, disabled=(run_mode != "Multiple Replications") or not (downtime_on), key="full_comparison_mode")
    
    if run_mode != "Multiple Replications":
        comparison_mode = False
    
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
            
            if comparison_mode:
                baseline_params = build_no_downtime_baseline(params)
                baseline_results = multiple_replications(single_run, baseline_params)
                baseline_summary = summarise_replications_with_ci(baseline_results)
                #show_replication_summary(baseline_summary, download_key="full_baseline")
                show_comparison(baseline_summary, summary, baseline_raw=baseline_results, downtime_raw=replication_results)
            else:
                show_replication_summary(summary, download_key="full_downtime")
                show_raw_replication_results(replication_results, download_key="full_downtime_raw")
                
# Builds a FullAEPArams object from sidebar input controls
def build_params() -> FullAEParams:
    st.sidebar.header("Full A&E Parameters")
    
    with st.sidebar.expander("Run Control Parameters", expanded=False):
        run_time = st.number_input("Run Time (minutes)", value=480.0, min_value=1.0, step=10.0)
        warmup_time = st.number_input("Warm Up Time (minutes)", value=0.0, min_value=0.0, step=10.0)
        random_seed = st.number_input("Random Seed", value=42, step=1)
        n_reps = st.number_input("Number of Replications", value=10, min_value=1, step=1)
    
    with st.sidebar.expander("Arrival Parameters", expanded=False):
        #mean_interarrival_time = st.sidebar.number_input("Mean Interarrival Time (minutes)", value=6.0, min_value=0.1, step=0.1)
    
        interarrival_time = st.number_input("Mean Interarrival Time", value=15.5, min_value=0.1, step=0.1)
        interarrival_shift = st.number_input("Interarrival Shift", value=-0.001, step=0.001)
    
    with st.sidebar.expander("Capacity Parameters", expanded=False):
        n_clerks = st.number_input("Number of Clerks", value=1, min_value=1, step=1)
        n_nurses = st.number_input("Number of Nurses", value=2, min_value=1, step=1)
        n_doctors = st.number_input("Number of Doctors", value=2, min_value=1, step=1)
        n_test_units = st.number_input("Number of Test Units", value=1, min_value=0, step=1)
        n_treatment_bays = st.number_input("Number of Treatment Bays", value=2, min_value=0, step=1)
    
    st.sidebar.subheader("Service Time Parameters")
    #mean_registration_time = st.sidebar.number_input("Mean Registration Time (minutes)", value=3.0, min_value=0.1, step=0.1)
    #mean_triage_time = st.sidebar.number_input("Mean Triage Time (minutes)", value=6.0, min_value=0.1, step=0.1)
    #mean_consultation_time = st.sidebar.number_input("Mean Consultation Time (minutes)", value=12.0, min_value=0.1, step=0.1)
    #mean_test_time = st.sidebar.number_input("Mean Test Time (minutes)", value=20.0, min_value=0.1, step=0.1)
    #mean_treatment_time = st.sidebar.number_input("Mean Treatment Time (minutes)", value=25.0, min_value=0.1, step=0.1)
    #mean_review_time = st.sidebar.number_input("Mean Review Time (minutes)", value=8.0, min_value=0.1, step=0.1)
    
    with st.sidebar.expander("Registration Distribution", expanded=False):
        registration_shape = st.number_input("Registration Shape", value=0.563, min_value=0.001, step=0.001)
        registration_scale = st.number_input("Registration Scale", value=2.16, min_value=0.001, step=0.01)
        registration_shift = st.number_input("Registration Shift", value=-0.5, step=0.1)
    
    with st.sidebar.expander("Triage Distribution", expanded=False):
        triage_time = st.number_input("Mean Triage Time", value=1.01, min_value=0.01, step=0.01)
        triage_shift = st.number_input("Triage Shift", value=-0.5, step=0.01)
    
    with st.sidebar.expander("Consultation Distribution", expanded=False):
        consultation_scale = st.number_input("Consultation Scale", value=13.1, min_value=0.01, step=0.1)
        consultation_shape = st.number_input("Consultation Shape", value=0.505, step=0.001)
    
    with st.sidebar.expander("Tests Distribution", expanded=False):
        test_time = st.number_input("Mean Test Time", value=2.56, min_value=0.001, step=0.01)
        test_shift = st.number_input("Test Shift", value=-0.001, step=0.001)
    
    with st.sidebar.expander("Treatment Distribution", expanded=False):
        treatment_scale = st.number_input("Treatment Scale", value=0.216, min_value=0.001, step=0.001)
        treatment_shape = st.number_input("Treatment Shape", value=0.259, min_value=0.001, step=0.001)
        treatment_shift = st.number_input("Treatment Shift", value=0.999, step=0.001)
    
    with st.sidebar.expander("Review Distribution", expanded=False):
        mean_review_time = st.number_input("Mean Review Time (minutes)", value=8.0, min_value=0.1, step=0.1)
    
    
    st.sidebar.subheader("Routing Parameters")
    
    with st.sidebar.expander("Routing after Consultation", expanded=False):
        p_discharge_after_consult = st.number_input("P(Discharge after Consultation)", value=0.5, min_value=0.0, max_value=1.0, step=0.05)
        p_tests_after_consult = st.number_input("P(Tests after Consultation)", value=0.3, min_value=0.0, max_value=1.0, step=0.05)
        p_treatment_after_consult = st.number_input("P(Treatment after Consultation)", value=0.15, min_value=0.0, max_value=1.0, step=0.05)
        p_admit_after_consult = st.number_input("P(Admit after Consultation)", value=0.05, min_value=0.0, max_value=1.0, step=0.05)
    
    with st.sidebar.expander("Routing after Tests", expanded=False):
        p_discharge_after_tests = st.number_input("P(Discharge after Tests)", value=0.70, min_value=0.0, max_value=1.0, step=0.05)
        p_treatment_after_tests = st.number_input("P(Treatment after Tests)", value=0.20, min_value=0.0, max_value=1.0, step=0.05)
        p_admit_after_tests = st.number_input("P(Admit after Tests)", value=0.10, min_value=0.0, max_value=1.0, step=0.05)
    
    with st.sidebar.expander("Routing after Treatment", expanded=False):
        p_discharge_after_treatment = st.number_input("P(Discharge after Treatment)", value=0.85, min_value=0.0, max_value=1.0, step=0.05)
        p_admit_after_treatment = st.number_input("P(Admit after Treatment)", value=0.15, min_value=0.0, max_value=1.0, step=0.05)  
    
    st.sidebar.subheader("Downtime Parameters")
    with st.sidebar.expander("Clerk Downtime", expanded=False):
        enable_clerk_downtime = st.checkbox("Enable Clerk Downtime", value=False)
        clerk_downtime_interval = st.number_input("Clerk Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_clerk_downtime)
        clerk_downtime_duration = st.number_input("Clerk Downtime Duration (minutes)", value=15.0, min_value=1.0, step=10.0, disabled=not enable_clerk_downtime)

    with st.sidebar.expander("Nurse Downtime", expanded=False):
        enable_nurse_downtime = st.checkbox("Enable Nurse Downtime", value=False)
        nurse_downtime_interval = st.number_input("Nurse Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_nurse_downtime)
        nurse_downtime_duration = st.number_input("Nurse Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_nurse_downtime)
    
    with st.sidebar.expander("Doctor Downtime", expanded=False):
        enable_doctor_downtime = st.checkbox("Enable Doctor Downtime", value=False)
        doctor_downtime_interval = st.number_input("Doctor Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_doctor_downtime)
        doctor_downtime_duration = st.number_input("Doctor Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_doctor_downtime)
    
    with st.sidebar.expander("Test Unit Downtime", expanded=False):
        enable_test_unit_downtime = st.checkbox("Enable Test Unit Downtime", value=False)
        test_unit_downtime_interval = st.number_input("Test Unit Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_test_unit_downtime)
        test_unit_downtime_duration = st.number_input("Test Unit Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_test_unit_downtime)
    
    with st.sidebar.expander("Treatment Bay Downtime", expanded=False):
        enable_treatment_bay_downtime = st.checkbox("Enable Treatment Bay Downtime", value=False)
        treatment_bay_downtime_interval = st.number_input("Treatment Bay Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_treatment_bay_downtime)
        treatment_bay_downtime_duration = st.number_input("Treatment Bay Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_treatment_bay_downtime)
    
    try:
        params = FullAEParams(
            run_time=float(run_time),
            warmup_time=float(warmup_time),
            random_seed=int(random_seed),
            n_reps=int(n_reps),
            
            #mean_interarrival_time=float(mean_interarrival_time),
            
            interarrival_time=float(interarrival_time),
            interarrival_shift=float(interarrival_shift),
            
            n_clerks=int(n_clerks),
            n_nurses=int(n_nurses),
            n_doctors=int(n_doctors),
            n_test_units=int(n_test_units),
            n_treatment_bays=int(n_treatment_bays),
            
            #mean_registration_time=float(mean_registration_time),
            #mean_triage_time=float(mean_triage_time),
            #mean_consultation_time=float(mean_consultation_time),
            #mean_test_time=float(mean_test_time),
            #mean_treatment_time=float(mean_treatment_time),
            
            registration_shape=float(registration_shape),
            registration_scale=float(registration_scale),
            registration_shift=float(registration_shift),
            
            triage_time=float(triage_time),
            triage_shift=float(triage_shift),
            
            consultation_scale=float(consultation_scale),
            consultation_shape=float(consultation_shape),
            
            test_time=float(test_time),
            test_shift=float(test_shift),
            
            treatment_scale=float(treatment_scale),
            treatment_shape=float(treatment_shape),
            treatment_shift=float(treatment_shift),
            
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
        
    return params
        
# Checks whether any downtime settings have been enabled.
def downtime_enabled(params: FullAEParams) -> bool:
    return (
        params.enable_clerk_downtime or
        params.enable_nurse_downtime or
        params.enable_doctor_downtime or
        params.enable_test_unit_downtime or
        params.enable_treatment_bay_downtime
    )

# Creates a matched baseline scenario by copying the current parameters without downtime settings.
def build_no_downtime_baseline(params: FullAEParams) -> FullAEParams:
    data = params.to_dict()
    data["enable_clerk_downtime"] = False
    data["enable_nurse_downtime"] = False   
    data["enable_doctor_downtime"] = False
    data["enable_test_unit_downtime"] = False
    data["enable_treatment_bay_downtime"] = False
    return FullAEParams(**data)

# Displays charts, KPI cards, raw results, and CSV export for a single simulation run.
def show_single_run_results(results: dict[str, float], download_key: str = "full_single_run_download") -> None:
    st.subheader("Single Run Results")
    
    #col1, col2, col3 = st.columns(3)
    #col1.metric("Patients Completed", f"{results['patients_completed']:.0f}")
    #col2.metric("Mean Total Wait (minutes)", f"{results['mean_total_wait']:.2f}")
    #col3.metric("Mean Response Time (minutes)", f"{results['mean_response_time']:.2f}")
    #
    #st.markdown("### Waiting Times")
    #w1, w2, w3, w4, w5, w6 = st.columns(6)
    #w1.metric("Registration Wait (minutes)", f"{results['mean_wait_registration']:.2f}")
    #w2.metric("Triage Wait (minutes)", f"{results['mean_wait_triage']:.2f}")
    #w3.metric("Consultation Wait (minutes)", f"{results['mean_wait_consultation']:.2f}")
    #w4.metric("Test Wait (minutes)", f"{results['mean_wait_tests']:.2f}")
    #w5.metric("Treatment Wait (minutes)", f"{results['mean_wait_treatment']:.2f}")
    #w6.metric("Review Wait (minutes)", f"{results['mean_wait_review']:.2f}")
    #
    #st.metric("Response Time (minutes)", f"{results['mean_response_time']:.2f}")
    #
    #st.markdown("### Average Queue Sizes")
    #q1, q2, q3, q4, q5 = st.columns(5)
    #q1.metric("Registration Queue", f"{results['avg_queue_registration']:.2f}")
    #q2.metric("Triage Queue", f"{results['avg_queue_triage']:.2f}")
    #q3.metric("Consultation Queue", f"{results['avg_queue_consultation']:.2f}")
    #q4.metric("Test Queue", f"{results['avg_queue_tests']:.2f}")
    #q5.metric("Treatment Queue", f"{results['avg_queue_treatment']:.2f}")
    #
    #st.markdown("### Resource Utilisation")
    #u1, u2, u3, u4, u5 = st.columns(5)
    #u1.metric("Clerk Utilisation", f"{results['utilisation_clerks']:.2%}")
    #u2.metric("Nurse Utilisation", f"{results['utilisation_nurses']:.2%}")
    #u3.metric("Doctor Utilisation", f"{results['utilisation_doctors']:.2%}")
    #u4.metric("Test Unit Utilisation", f"{results['utilisation_test_units']:.2%}")
    #u5.metric("Treatment Bay Utilisation", f"{results['utilisation_treatment_bays']:.2%}")
    #
    #st.markdown("### Patient Outcomes")
    #o1, o2, o3, o4 = st.columns(4)
    #o1.metric("Discharged", f"{results['n_discharged']:.0f}")
    #o2.metric("Tests", f"{results['n_tests']:.0f}")
    #o3.metric("Treatments", f"{results['n_treatments']:.0f}")
    #o4.metric("Admitted", f"{results['n_admitted']:.0f}")
    
    show_kpi_cards(
        [
            ("Patients Completed", f"{results['patients_completed']:.0f}"),
            ("Mean Total Wait (minutes)", f"{results['mean_total_wait']:.2f}"),
            ("Mean Length of Stay (minutes)", f"{results['mean_los']:.2f}"),
            ("Mean Response Time (minutes)", f"{results['mean_response_time']:.2f}")
        ]
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        show_metric_chart(
            {
                "Registration Wait": results['mean_wait_registration'],
                "Triage Wait": results['mean_wait_triage'],
                "Consultation Wait": results['mean_wait_consultation'],
                "Tests Wait": results['mean_wait_tests'],
                "Treatment Wait": results['mean_wait_treatment'],
                "Review Wait": results['mean_wait_review']
            },
            title="Mean Waiting Times",
            xlabel="Minutes"
        )
        
        show_metric_chart(
            {
                "Registration Queue": results["avg_queue_registration"],
                "Triage Queue": results["avg_queue_triage"],
                "Consultation Queue": results["avg_queue_consultation"],
                "Tests Queue": results["avg_queue_tests"],
                "Treatment Queue": results["avg_queue_treatment"]
            },
            title="Average Queue Sizes",
            xlabel="Average Queue Size"
        )
        
    with col2:
        show_metric_chart(
            {
                "Clerks": results["utilisation_clerks"],
                "Nurses": results["utilisation_nurses"],
                "Doctors": results["utilisation_doctors"],
                "Test Units": results["utilisation_test_units"],
                "Treatment Bays": results["utilisation_treatment_bays"]
            },
            title="Resource Utilisation",
            xlabel="Utilisation (%)"
        )
        
        show_metric_chart(
            {
                "Discharged": results["n_discharged"],
                "Tests": results["n_tests"],
                "Treatments": results["n_treatments"],
                "Admitted": results["n_admitted"]
            },
            title="Patient Outcomes",
            xlabel="Count"
        )
    
    with st.expander("Show Raw Results"):
        st.json(results)
        
    download_dict(results, filename="single_run_results.csv", label="Export Single Run Results as CSV", key=download_key)
        
# Displays mean results, confidence intervals, charts, and CSV export for replications.
def show_replication_summary(summary: dict[str, dict[str, float]], download_key: str = "full_replication_summary_download") -> None:
    st.subheader("Replication Summary")
    
    #col1, col2, col3 = st.columns(3)
    #col1.metric("Patients Completed (mean)", f"{summary['patients_completed']['mean']:.2f}")
    #col2.metric("Mean Total Wait (mean)", f"{summary['mean_total_wait']['mean']:.2f}")
    #col3.metric("Mean Response Time (mean)", f"{summary['mean_response_time']['mean']:.2f}")
    #
    #st.markdown("### Waiting Times (mean)")
    #w1, w2, w3, w4, w5, w6 = st.columns(6)
    #w1.metric("Registration Wait", f"{summary['mean_wait_registration']['mean']:.2f}")
    #w2.metric("Triage Wait", f"{summary['mean_wait_triage']['mean']:.2f}")
    #w3.metric("Consultation Wait", f"{summary['mean_wait_consultation']['mean']:.2f}")
    #w4.metric("Test Wait", f"{summary['mean_wait_tests']['mean']:.2f}")
    #w5.metric("Treatment Wait", f"{summary['mean_wait_treatment']['mean']:.2f}")
    #w6.metric("Review Wait", f"{summary['mean_wait_review']['mean']:.2f}")

    #st.metric("Response Time (mean)", f"{summary['mean_response_time']['mean']:.2f}")
    #
    #st.markdown("### Average Queue Sizes (mean)")
    #q1, q2, q3, q4, q5 = st.columns(5)
    #q1.metric("Registration Queue", f"{summary['avg_queue_registration']['mean']:.2f}")
    #q2.metric("Triage Queue", f"{summary['avg_queue_triage']['mean']:.2f}")
    #q3.metric("Consultation Queue", f"{summary['avg_queue_consultation']['mean']:.2f}")
    #q4.metric("Test Queue", f"{summary['avg_queue_tests']['mean']:.2f}")
    #q5.metric("Treatment Queue", f"{summary['avg_queue_treatment']['mean']:.2f}")

    #st.markdown("### Resource Utilisation (mean)")
    #u1, u2, u3, u4, u5 = st.columns(5)
    #u1.metric("Clerk Utilisation", f"{summary['utilisation_clerks']['mean']:.2%}")
    #u2.metric("Nurse Utilisation", f"{summary['utilisation_nurses']['mean']:.2%}")
    #u3.metric("Doctor Utilisation", f"{summary['utilisation_doctors']['mean']:.2%}")
    #u4.metric("Test Unit Utilisation", f"{summary['utilisation_test_units']['mean']:.2%}")
    #u5.metric("Treatment Bay Utilisation", f"{summary['utilisation_treatment_bays']['mean']:.2%}")
    #
    #st.markdown("### Patient Outcomes (mean)")
    #o1, o2, o3, o4 = st.columns(4)
    #o1.metric("Discharged", f"{summary['n_discharged']['mean']:.0f}")
    #o2.metric("Tests", f"{summary['n_tests']['mean']:.0f}")
    #o3.metric("Treatments", f"{summary['n_treatments']['mean']:.0f}")
    #o4.metric("Admitted", f"{summary['n_admitted']['mean']:.0f}")

    #st.markdown("### Confidence Intervals")
    #st.write(f"Mean Total Wait CI: ({summary['mean_total_wait']['ci_low']:.2f}, {summary['mean_total_wait']['ci_high']:.2f})")
    #st.write(f"Mean Length of Stay CI: ({summary['mean_los']['ci_low']:.2f}, {summary['mean_los']['ci_high']:.2f})")
    #st.write(f"Patients Completed CI: ({summary['patients_completed']['ci_low']:.2f}, {summary['patients_completed']['ci_high']:.2f})")
    
    show_kpi_cards(
        [
            ("Patients Completed (mean)", f"{summary['patients_completed']['mean']:.2f}"),
            ("Mean Total Wait (mean)", f"{summary['mean_total_wait']['mean']:.2f}"),
            ("Mean Length of Stay (mean)", f"{summary['mean_los']['mean']:.2f}"),
            ("Mean Response Time (mean)", f"{summary['mean_response_time']['mean']:.2f}")
        ]
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        show_metric_chart(
            {
                "Registration Wait": summary["mean_wait_registration"]["mean"],
                "Triage Wait": summary["mean_wait_triage"]["mean"],
                "Consultation Wait": summary["mean_wait_consultation"]["mean"],
                "Tests Wait": summary["mean_wait_tests"]["mean"],
                "Treatment Wait": summary["mean_wait_treatment"]["mean"],
                "Review Wait": summary["mean_wait_review"]["mean"]
            },
            title="Mean Waiting Times",
            xlabel="Minutes"
        )
        
        show_metric_chart(
            {
                "Registration Queue": summary["avg_queue_registration"]["mean"],
                "Triage Queue": summary["avg_queue_triage"]["mean"],
                "Consultation Queue": summary["avg_queue_consultation"]["mean"],
                "Tests Queue": summary["avg_queue_tests"]["mean"],
                "Treatment Queue": summary["avg_queue_treatment"]["mean"],
                #"Review Queue": summary["avg_queue_review"]["mean"]
            },
            title="Mean Queue Sizes",
            xlabel="Average Queue Size"
        )
        
    with col2:
        show_metric_chart(
            {
                "Clerk Utilisation": summary["utilisation_clerks"]["mean"],
                "Nurse Utilisation": summary["utilisation_nurses"]["mean"],
                "Doctor Utilisation": summary["utilisation_doctors"]["mean"],
                "Test Unit Utilisation": summary["utilisation_test_units"]["mean"],
                "Treatment Bay Utilisation": summary["utilisation_treatment_bays"]["mean"]
            },
            title="Mean Resource Utilisation",
            xlabel="Utilisation (%)"
        )
        
        show_metric_chart(
            {
                "Discharged": summary["n_discharged"]["mean"],
                "Tests": summary["n_tests"]["mean"],
                "Treatments": summary["n_treatments"]["mean"],
                "Admitted": summary["n_admitted"]["mean"]
            },
            title="Mean Patient Outcomes",
            xlabel="Count"
        )
        
        show_ci_chart(
            summary=summary,
            metrics=["patients_completed", "mean_total_wait", "mean_response_time", "mean_los"]
        )
    
    with st.expander("Show Detailed Summary"):
        st.json(summary)
        
    summary_download(summary, filename="replication_summary.csv", label="Export Replication Results as CSV", key=download_key)

# Displays baseline comparison vs downtime comparison outputs.
def show_comparison(
    baseline_summary: dict[str, dict[str, float]], 
    downtime_summary: dict[str, dict[str, float]],
    baseline_raw: list[dict[str, float]] | None = None,
    downtime_raw: list[dict[str, float]] | None = None
) -> None:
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
    
    show_kpi_comparison_cards(baseline_summary, downtime_summary)
    
    show_comparison_chart(
        [{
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
        }],
        title="Key KPI Comparison"
    )
    
    show_comparison_table(
        baseline_summary=baseline_summary, 
        downtime_summary=downtime_summary, 
        metrics=metrics,
        title="Baseline vs Downtime Comparison",
        baseline_label="Baseline Mean",
        downtime_label="Downtime Mean",
        download_key="full_comparison_table"
    )
    
    with st.expander("Show Individual Downtime Summary"):
        st.markdown("### Downtime Summary")
        show_replication_summary(downtime_summary, download_key="full_downtime")
        show_raw_replication_results(downtime_raw, download_key="full_downtime_raw")
    
    with st.expander("Show Individual Baseline Summary"):
        st.markdown("### Baseline Summary")
        show_replication_summary(baseline_summary, download_key="full_baseline")
        show_raw_replication_results(baseline_raw, download_key="full_baseline_raw")