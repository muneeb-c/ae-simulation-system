import streamlit as st

from ae_sim.models.mini_ae.params import MiniAEParams
from ae_sim.models.mini_ae.model import single_run

st.title("Mini A&E Simulation")

params = MiniAEParams()
results = single_run(params)

st.subheader("Throughput")
st.metric("Patients Completed", results["patients_completed"])

st.subheader("Waiting Times")
st.write(f"Registration: {results['mean_wait_registration']:.2f} minutes")
st.write(f"Triage: {results['mean_wait_triage']:.2f} minutes")
st.write(f"Consultation: {results['mean_wait_consultation']:.2f} minutes")
st.write(f"Total Wait: {results['mean_total_wait']:.2f} minutes")
st.write(f"Response Time: {results['mean_response_time']:.2f} minutes")
st.write(f"Length of Stay: {results['mean_los']:.2f} minutes")

st.subheader("Average Queue Sizes")
st.write(f"Registration Queue: {results['avg_queue_registration']:.2f}")
st.write(f"Triage Queue: {results['avg_queue_triage']:.2f}")
st.write(f"Consultation Queue: {results['avg_queue_consultation']:.2f}")

st.subheader("Resource Utilisation")
st.write(f"Clerk Utilisation: {results['utilisation_clerks']:.2%}")
st.write(f"Nurse Utilisation: {results['utilisation_nurses']:.2%}")
st.write(f"Doctor Utilisation: {results['utilisation_doctors']:.2%}")