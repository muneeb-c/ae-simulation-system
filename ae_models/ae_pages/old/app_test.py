import streamlit as st

from ae_sim.models.mini_ae.params import MiniAEParams
from ae_sim.models.mini_ae.model import single_run
from ae_sim.common.experiments import multiple_replications, summarise_replications_with_ci

st.title("Mini A&E Simulation with Replications")

params = MiniAEParams(n_reps=5)

results = multiple_replications(single_run, params)
summary = summarise_replications_with_ci(results)

st.write(summary)