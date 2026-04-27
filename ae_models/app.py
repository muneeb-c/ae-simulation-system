from __future__ import annotations

import streamlit as st

from ae_pages.ui.ae_mini_ui import render_mini_ae_model
from ae_pages.ui.ae_full_ui import render_full_ae_model

def main() -> None:
    st.set_page_config(page_title="A&E Simulation Modelling Tool", layout="wide")
    
    st.title("A&E Simulation Modelling Tool")
    st.caption("A web based discrete event simulation tool for exploring healthcare resource allocation and operational performance analysis")
    
    st.markdown(
        """
        Use the selector to choose between models:
        - **Mini A&E**: A simplified patient flow model for baseline experimentation.
        - **Full A&E**: A more detailed patient flow model with branching pathways and additional resources
        """
    )
    
    model_type = st.selectbox("Select Model", ["Mini A&E", "Full A&E"], index=0) 
    
    st.divider()
    
    if model_type == "Mini A&E":
        render_mini_ae_model()
    elif model_type == "Full A&E":
        render_full_ae_model()
        
if __name__ == "__main__":
    main()
    

