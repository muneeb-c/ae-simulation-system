from __future__ import annotations

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Dispays individua replication results in an expandabler table.
def show_raw_replication_results(replication_results: list[dict[str, float]], download_key: str | None = None) -> None:
    st.markdown("### Individual Replication Results")
    df = pd.DataFrame(replication_results)
    
    with st.expander("Show Raw Replication Results"):
        #st.write(replication_results) 
        st.dataframe(df, use_container_width=True, hide_index=True)
        download_dataframe(df, filename="replication_results.csv", label="Export Replication Results as CSV", key=download_key)
        
# Builds a comparison dataframe comparing baseline and downtime summaries.
def build_comparison(
    baseline_summary: dict[str, dict[str, float]],
    downtime_summary: dict[str, dict[str, float]],
    
    metrics: list[str],
    
    baseline_label: str = "Baseline Mean",
    downtime_label: str = "Downtime Mean"
#) -> list[dict[str, float | str]]:
) -> pd.DataFrame:
    rows = []
    
    for metric in metrics:
        baseline_mean = baseline_summary[metric]["mean"]
        downtime_mean = downtime_summary[metric]["mean"]
        change = downtime_mean - baseline_mean
        
        percent_change = 0.0
        if baseline_mean != 0:
            percent_change = (change / baseline_mean) * 100
            
        rows.append({
            "Metric": metric,
            baseline_label: baseline_mean,
            downtime_label: downtime_mean,
            "Change": change,
            "Percent Change": percent_change
        })
    #return rows
    df = pd.DataFrame(rows)
    return df

# the baseline vs downtime comparison table.
def show_comparison_table(
    baseline_summary: dict[str, dict[str, float]],
    downtime_summary: dict[str, dict[str, float]],
    
    metrics: list[str],
    
    title: str = "Baseline vs Downtime Comparison",
    baseline_label: str = "Baseline Mean",
    downtime_label: str = "Downtime Mean",
    download_key: str | None = None
) -> None:
    st.subheader(title)
    
    comparison_rows = build_comparison(baseline_summary, downtime_summary, metrics, baseline_label, downtime_label)
    
    #st.dataframe(pd.DataFrame(comparison_rows), use_container_width=True)
    
    for col in [baseline_label, downtime_label, "Change", "Percent Change"]:
        comparison_rows[col] = comparison_rows[col].map(lambda x: round(x, 3))
        
    st.dataframe(comparison_rows, use_container_width=True, hide_index=True)
    
    download_dataframe(comparison_rows, filename="baseline_vs_downtime_comparison.csv", label="Export Comparison Table as CSV", key=download_key)

# Displays a horizontal bar chart comapring baseline and downtime values.
def show_comparison_chart(
    chart_rows: list[dict[str, float | str]],
    title: str = "Baseline vs Downtime Comparison Chart"
) -> None:
    st.markdown(f"### {title}")
    
    #chart_df = pd.DataFrame(chart_rows).set_index("Metric")
    #st.bar_chart(chart_df)
    
    chart_df = pd.DataFrame(chart_rows)
    chart_df = chart_df.iloc[::-1]
    
    fig, ax = plt.subplots(figsize=(10, max(4, len(chart_df) * 0.55)))
    y_pos = range(len(chart_df))
    
    ax.barh([y - 0.2 for y in y_pos], chart_df["Baseline"], height=0.4, label="Baseline Mean")
    ax.barh([y + 0.2 for y in y_pos], chart_df["Downtime"], height=0.4, label="Downtime Mean")
    
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(chart_df["Metric"])
    ax.set_xlabel("Value")
    ax.set_title(title)
    ax.legend()
    
    plt.tight_layout()
    st.pyplot(fig)
    
# Displays a generic bar chart for grouped metrics.
def show_metric_chart(
    data: dict[str, float],
    title: str,
    xlabel: str = "Value"
) -> None:
    labels = list(data.keys())
    values = list(data.values())
    
    fig, ax = plt.subplots(figsize=(8, max(3.5, len(labels) * 0.55)))
    ax.barh(labels, values)
    ax.set_xlabel(xlabel)
    ax.set_title(title)
    
    plt.tight_layout()
    st.pyplot(fig)
    
# Displays confidenced interval results in a table.
def show_ci_chart(
    summary: dict[str, dict[str, float]],
    metrics: list[str],
    title: str = "Confidence Intervals Tables"
) -> None:
    rows = []
    
    for metric in metrics:
        if metric in summary and "ci_low" in summary[metric] and "ci_high" in summary[metric]:
            rows.append({
                "Metric": metric,
                "Mean": round(summary[metric]["mean"], 3),
                "CI Low": round(summary[metric]["ci_low"], 3),
                "CI High": round(summary[metric]["ci_high"], 3)
            })
    
    if rows:
        st.markdown(f"### {title}")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# Displays summary KPIs as metric cards.
def show_kpi_cards(kpis: list[tuple[str, str]]) -> None:
    cols = st.columns(len(kpis))
    for col, (label, value) in zip(cols, kpis):
        col.metric(label, value)
        
def show_kpi_comparison_cards(
    baseline_summary: dict[str, dict[str, float]],
    downtime_summary: dict[str, dict[str, float]]
) -> None:
    #def format_kpi(metric: str, is_int: bool = False) -> tuple[str, str, str]:
    #    baseline = baseline_summary[metric]["mean"]
    #    downtime = downtime_summary[metric]["mean"]
    #    change = downtime - baseline
    #    
    #    if is_int:
    #        baseline_value = f"{baseline:.0f}"
    #        downtime_value = f"{downtime:+.0f}"
    #    else:
    #        baseline_value = f"{baseline:.2f}"
    #        downtime_value = f"{downtime:+.2f}"
    #    return baseline_value, downtime_value
    
    col1, col2, col3, col4 = st.columns(4)
    
    #baseline_value, downtime_value = format_kpi("patients_completed", is_int=True)
    #col1.metric("Patients Completed", baseline_value, downtime_value)
    
    #baseline_value, downtime_value = format_kpi("mean_total_wait")
    #col2.metric("Mean Total Wait", baseline_value, downtime_value)
    
    ##baseline_value, downtime_value = format_kpi("mean_los")
    #col3.metric("Mean Length of Stay", baseline_value, downtime_value)
    
    #baseline_value, downtime_value = format_kpi("mean_response_time")
    #col4.metric("Mean Response Time", baseline_value, downtime_value)
    
    with col1:
        st.markdown("**Patients Completed**")
        st.write(f"Baseline: {baseline_summary['patients_completed']['mean']:.0f}")
        st.write(f"Downtime: {downtime_summary['patients_completed']['mean']:.0f}")
        
    with col2:
        st.markdown("**Mean Total Wait**")
        st.write(f"Baseline: {baseline_summary['mean_total_wait']['mean']:.2f}")
        st.write(f"Downtime: {downtime_summary['mean_total_wait']['mean']:.2f}")
        
    with col3:
        st.markdown("**Mean Length of Stay**")
        st.write(f"Baseline: {baseline_summary['mean_los']['mean']:.2f}")
        st.write(f"Downtime: {downtime_summary['mean_los']['mean']:.2f}")
        
    with col4:
        st.markdown("**Mean Response Time**")
        st.write(f"Baseline: {baseline_summary['mean_response_time']['mean']:.2f}")
        st.write(f"Downtime: {downtime_summary['mean_response_time']['mean']:.2f}")

# Converts a dicitonary to CSV and adds a download button.
def download_dict(data: dict, filename: str, label: str = "Download CSV", key: str | None = None) -> None:
    df = pd.DataFrame([data])
    st.download_button(label=label, data=df.to_csv(index=False), file_name=filename, mime="text/csv", key=key)
    
def download_dataframe(df: pd.DataFrame, filename: str, label: str = "Download CSV", key: str | None = None) -> None:
    st.download_button(label=label, data=df.to_csv(index=False), file_name=filename, mime="text/csv", key=key)
    
def summary_dataframe(summary: dict[str, dict[str, float]]) -> pd.DataFrame:
    rows = []
    
    for metric, values in summary.items():
        row = {"Metric": metric}
        row.update(values)
        rows.append(row)
        
    return pd.DataFrame(rows)

def summary_download(summary: dict[str, dict[str, float]], filename: str = "summary_results.csv", label: str = "Download Summary Results as CSV", key: str | None = None) -> None:
    df = summary_dataframe(summary)
    download_dataframe(df, filename=filename, label=label, key=key)