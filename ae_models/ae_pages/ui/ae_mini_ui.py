from __future__ import annotations

import streamlit as st

from ae_sim.common.experiments import multiple_replications, summarise_replications_with_ci
from ae_sim.models.mini_ae.model import single_run
from ae_sim.models.mini_ae.params import MiniAEParams
from .shared_ui import show_raw_replication_results, show_comparison_table, show_comparison_chart, show_metric_chart, show_ci_chart, show_kpi_cards, show_kpi_comparison_cards, summary_download, download_dict

# Streamlit UI for the Mini A&E model.
# Handles parameter inputl, simlulation execution, result display, comparison mode, and result export.

# Renders the Mini A&E interface and controls the selected run mode.
def render_mini_ae_model() -> None:
    st.markdown("## Mini A&E Model")
    st.caption("A simplified A&E patient flow model including registration, triage, consultation, and exit for baseline experimentation..")
    
    run_mode = st.sidebar.radio("Select Run Mode", options=["Single Run", "Multiple Replications"], index=1, key="mini_run_mode")

    params = build_params()
    downtime_on = downtime_enabled(params)
    
    # Comparison mode is only available for multiple replications when downtime is enabled.
    compararison_mode = st.sidebar.checkbox("Enable Baseline Comparison (for downtime experimentation)", value=False, disabled=(run_mode != "Multiple Replications") or not (downtime_on), key="mini_comparison_mode")
    
    if run_mode != "Multiple Replications":
        compararison_mode = False
    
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
            
            if compararison_mode:
                baseline_params = build_no_downtime_baseline(params)
                baseline_results = multiple_replications(single_run, baseline_params)
                baseline_summary = summarise_replications_with_ci(baseline_results)
                #show_replication_summary(baseline_summary, download_key="mini_baseline")
                show_comparison(baseline_summary, summary, baseline_raw=baseline_results, downtime_raw=replication_results)
            else:
                show_replication_summary(summary, download_key="mini_downtime")
                show_raw_replication_results(replication_results, download_key="mini_downtime_raw")

# Builds a MiniAEPArams object from sidebar input controls             
def build_params() -> MiniAEParams:
    st.sidebar.markdown("### Mini A&E Parameters")
    
    with st.sidebar.expander("Run Control Parameters", expanded=False):
        run_time = st.number_input("Run Time (minutes)", value=480.0, min_value=1.0, step=10.0)
        warmup_time = st.number_input("Warm Up Time (minutes)", value=0.0, min_value=0.0, step=10.0)
        random_seed = st.number_input("Random Seed", value=42, step=1)
        n_reps = st.number_input("Number of Replications", value=10, min_value=1, step=1)
    
    with st.sidebar.expander("Arrival Parameters", expanded=False):
        mean_interarrival_time = st.number_input("Mean Interarrival Time (minutes)", value=6.0, min_value=0.1, step=0.1)
    
    with st.sidebar.expander("Capacity Parameters", expanded=False):
        n_clerks = st.number_input("Number of Clerks", value=1, min_value=1, step=1)
        n_nurses = st.number_input("Number of Nurses", value=1, min_value=1, step=1)
        n_doctors = st.number_input("Number of Doctors", value=1, min_value=1, step=1)
    
    with st.sidebar.expander("Service Time Parameters", expanded=False):
        mean_registration_time = st.number_input("Mean Registration Time (minutes)", value=3.0, min_value=0.1, step=0.1)
        mean_triage_time = st.number_input("Mean Triage Time (minutes)", value=6.0, min_value=0.1, step=0.1)
        mean_consultation_time = st.number_input("Mean Consultation Time (minutes)", value=12.0, min_value=0.1, step=0.1)
    
    with st.sidebar.expander("Downtime Parameters", expanded=False):
        enable_clerk_downtime = st.checkbox("Enable Clerk Downtime", value=False)
        clerk_downtime_interval = st.number_input("Clerk Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_clerk_downtime)
        clerk_downtime_duration = st.number_input("Clerk Downtime Duration (minutes)", value=15.0, min_value=1.0, step=10.0, disabled=not enable_clerk_downtime)

        enable_nurse_downtime = st.checkbox("Enable Nurse Downtime", value=False)
        nurse_downtime_interval = st.number_input("Nurse Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_nurse_downtime)
        nurse_downtime_duration = st.number_input("Nurse Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_nurse_downtime)

        enable_doctor_downtime = st.checkbox("Enable Doctor Downtime", value=False)
        doctor_downtime_interval = st.number_input("Doctor Downtime Interval (minutes)", value=240.0, min_value=1.0, step=10.0, disabled=not enable_doctor_downtime)
        doctor_downtime_duration = st.number_input("Doctor Downtime Duration (minutes)", value=20.0, min_value=1.0, step=10.0, disabled=not enable_doctor_downtime)
    
    try:
        params = MiniAEParams(
            run_time=float(run_time),
            warmup_time=float(warmup_time),
            random_seed=int(random_seed),
            n_reps=int(n_reps),
            mean_interarrival_time=float(mean_interarrival_time),
            n_clerks=int(n_clerks),
            n_nurses=int(n_nurses),
            n_doctors=int(n_doctors),
            mean_registration_time=float(mean_registration_time),
            mean_triage_time=float(mean_triage_time),
            mean_consultation_time=float(mean_consultation_time),
            enable_clerk_downtime=enable_clerk_downtime,
            clerk_downtime_interval=float(clerk_downtime_interval),
            clerk_downtime_duration=float(clerk_downtime_duration),
            enable_nurse_downtime=enable_nurse_downtime,
            nurse_downtime_interval=float(nurse_downtime_interval),
            nurse_downtime_duration=float(nurse_downtime_duration),
            enable_doctor_downtime=enable_doctor_downtime,
            doctor_downtime_interval=float(doctor_downtime_interval),
            doctor_downtime_duration=float(doctor_downtime_duration)
        )
    except ValueError as e:
        st.error(f"Invalid parameter configuration: {e}")
        st.stop()
        
    return params
        
# Checks whether any downtime settings have been enabled.
def downtime_enabled(params: MiniAEParams) -> bool:
    return (
        params.enable_clerk_downtime or
        params.enable_nurse_downtime or
        params.enable_doctor_downtime
    )
    
# Creates a matched baseline scenario by copying the current parameters without downtime settings.
def build_no_downtime_baseline(params: MiniAEParams) -> MiniAEParams:
    data = params.to_dict()
    data["enable_clerk_downtime"] = False
    data["enable_nurse_downtime"] = False   
    data["enable_doctor_downtime"] = False
    return MiniAEParams(**data)

# Displays charts, KPI cards, raw results, and CSV export for a single simulation run.
def show_single_run_results(results: dict[str, float], download_key: str = "mini_single_run_download") -> None:
    st.subheader("Single Run Results")
    
    #col1, col2, col3 = st.columns(3)
    #col1.metric("Patients Completed", f"{results['patients_completed']:.0f}")
    #col2.metric("Mean Total Wait (minutes)", f"{results['mean_total_wait']:.2f}")
    #col3.metric("Mean Response Time (minutes)", f"{results['mean_response_time']:.2f}")
    #
    #st.markdown("### Waiting Times")
    #w1, w2, w3 = st.columns(3)
    #w1.metric("Registration Wait (minutes)", f"{results['mean_wait_registration']:.2f}")
    #w2.metric("Triage Wait (minutes)", f"{results['mean_wait_triage']:.2f}")
    #w3.metric("Consultation Wait (minutes)", f"{results['mean_wait_consultation']:.2f}")
    #
    #st.metric("Response Time (minutes)", f"{results['mean_response_time']:.2f}")
    #
    #st.markdown("### Average Queue Sizes")
    #q1, q2, q3 = st.columns(3)
    #q1.metric("Registration Queue", f"{results['avg_queue_registration']:.2f}")
    #q2.metric("Triage Queue", f"{results['avg_queue_triage']:.2f}")
    #q3.metric("Consultation Queue", f"{results['avg_queue_consultation']:.2f}")
    #
    #st.markdown("### Resource Utilisation")
    #u1, u2, u3 = st.columns(3)
    #u1.metric("Clerk Utilisation", f"{results['utilisation_clerks']:.2%}")
    #u2.metric("Nurse Utilisation", f"{results['utilisation_nurses']:.2%}")
    #u3.metric("Doctor Utilisation", f"{results['utilisation_doctors']:.2%}")
    
        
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
                "Registration Wait": results["mean_wait_registration"],
                "Triage Wait": results["mean_wait_triage"],
                "Consultation Wait": results["mean_wait_consultation"]
            },
            title="Mean Waiting Times",
            xlabel="Minutes"
        )
        
        show_metric_chart(
            {
                "Registration Queue": results["avg_queue_registration"],
                "Triage Queue": results["avg_queue_triage"],
                "Consultation Queue": results["avg_queue_consultation"]
            },
            title="Average Queue Sizes",
            xlabel="Average Queue Size"
        )
        
    with col2:
        show_metric_chart(
            {
                "Clerk Utilisation": results["utilisation_clerks"],
                "Nurse Utilisation": results["utilisation_nurses"],
                "Doctor Utilisation": results["utilisation_doctors"]
            },
            title="Mean Resource Utilisation",
            xlabel="Utilisation (%)"
        )
            
    with st.expander("Show Raw Results"):
        st.json(results)
        
    download_dict(results, filename="single_run_results.csv", label="Export Single Run Results as CSV", key=download_key)
    
# Displays mean results, confidence intervals, charts, and CSV export for replications.
def show_replication_summary(summary: dict[str, dict[str, float]], download_key: str = "mini_replication_summary_download") -> None:
    st.subheader("Replication Summary")
    
    #col1, col2, col3 = st.columns(3)
    #col1.metric("Patients Completed (mean)", f"{summary['patients_completed']['mean']:.2f}")
    #col2.metric("Mean Total Wait (mean)", f"{summary['mean_total_wait']['mean']:.2f}")
    #col3.metric("Mean Response Time (mean)", f"{summary['mean_response_time']['mean']:.2f}")
    #
    #st.markdown("### Waiting Times (mean)")
    #w1, w2, w3 = st.columns(3)
    #w1.metric("Registration Wait", f"{summary['mean_wait_registration']['mean']:.2f}")
    #w2.metric("Triage Wait", f"{summary['mean_wait_triage']['mean']:.2f}")
    #w3.metric("Consultation Wait", f"{summary['mean_wait_consultation']['mean']:.2f}")
    #
    #st.metric("Response Time (mean)", f"{summary['mean_response_time']['mean']:.2f}")
    #
    #st.markdown("### Average Queue Sizes (mean)")
    #q1, q2, q3 = st.columns(3)
    #q1.metric("Registration Queue", f"{summary['avg_queue_registration']['mean']:.2f}")
    #q2.metric("Triage Queue", f"{summary['avg_queue_triage']['mean']:.2f}")
    #q3.metric("Consultation Queue", f"{summary['avg_queue_consultation']['mean']:.2f}")
    #
    #st.markdown("### Resource Utilisation (mean)")
    #u1, u2, u3 = st.columns(3)
    #u1.metric("Clerk Utilisation", f"{summary['utilisation_clerks']['mean']:.2%}")
    #u2.metric("Nurse Utilisation", f"{summary['utilisation_nurses']['mean']:.2%}")
    #u3.metric("Doctor Utilisation", f"{summary['utilisation_doctors']['mean']:.2%}")    
    #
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
                "Consultation Wait": summary["mean_wait_consultation"]["mean"]
            },
            title="Mean Waiting Times",
            xlabel="Minutes"
        )
        
        show_metric_chart(
            {
                "Registration Queue": summary["avg_queue_registration"]["mean"],
                "Triage Queue": summary["avg_queue_triage"]["mean"],
                "Consultation Queue": summary["avg_queue_consultation"]["mean"]
            },
            title="Mean Queue Sizes",
            xlabel="Average Queue Size"
        )
        
    with col2:
        show_metric_chart(
            {
                "Clerk Utilisation": summary["utilisation_clerks"]["mean"],
                "Nurse Utilisation": summary["utilisation_nurses"]["mean"],
                "Doctor Utilisation": summary["utilisation_doctors"]["mean"]
            },
            title="Mean Resource Utilisation",
            xlabel="Utilisation (%)"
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
        
        "mean_total_wait",
        "mean_response_time",
        
        "avg_queue_registration",
        "avg_queue_triage",
        "avg_queue_consultation",
        
        "utilisation_clerks",
        "utilisation_nurses",
        "utilisation_doctors"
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
        metrics=metrics, title="Baseline vs Downtime Summary Comparison", 
        baseline_label="Baseline Mean", 
        downtime_label="Downtime Mean",
        download_key="mini_comparison_table"
    )
    
    with st.expander("Show Individual Downtime Summary"):
        st.markdown("### Downtime Summary")
        show_replication_summary(downtime_summary, download_key="mini_downtime")
        show_raw_replication_results(downtime_raw, download_key="mini_downtime_raw")
    
    with st.expander("Show Individual Baseline Summary"):
        st.markdown("### Baseline Summary")
        show_replication_summary(baseline_summary, download_key="mini_baseline")
        show_raw_replication_results(baseline_raw, download_key="mini_baseline_raw")
