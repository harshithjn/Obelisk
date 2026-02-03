import streamlit as st
import requests
import pandas as pd
from datetime import datetime

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Audit Logs", layout="wide")

st.markdown("## Blockchain Audit Registry")
st.markdown("Immutable record of all system interactions. Sourced directly from the distributed ledger.")

# Filters
with st.expander("Filter Options", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date")
    with col2:
        user_filter = st.text_input("Filter by User Hash")

if st.button("Refresh Registry"):
    st.rerun()

try:
    response = requests.get(f"{API_URL}/audit-logs")
    if response.status_code == 200:
        logs = response.json()
        if logs:
            df = pd.DataFrame(logs)
            
            # Convert timestamp
            df['timestamp_utc'] = df['timestamp'].apply(
                lambda x: datetime.fromtimestamp(x).strftime('%Y-%m-%d %H:%M:%S')
            )
            
            # Reorder
            cols = ['timestamp_utc', 'user_hash', 'model', 'prompt_hash', 'response_hash']
            df_display = df[cols]
            
            # Apply filters (basic implementation)
            if user_filter:
                df_display = df_display[df_display['user_hash'].str.contains(user_filter)]
            
            st.dataframe(
                df_display, 
                use_container_width=True,
                height=600,
                hide_index=True
            )
            
            st.markdown(f"**Total Records Fetched:** {len(df)}")
        else:
            st.info("No records found in the registry.")
    else:
        st.error(f"Failed to fetch registry data: {response.text}")
except Exception as e:
    st.error(f"Connection Failure: {e}")
