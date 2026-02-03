import streamlit as st
import pandas as pd
import requests
import hashlib
import sys
import os
from datetime import datetime

# API Configuration
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Obelisk Audit Dashboard",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Obelisk Audit Dashboard")
st.markdown("### Immutable Ledger of AI Interactions")

# Sidebar for status
st.sidebar.header("System Status")
try:
    health = requests.get(f"{API_URL}/health").json()
    st.sidebar.success(f"API: Online")
    if health.get("blockchain_connected"):
        st.sidebar.success("Blockchain: Connected")
    else:
        st.sidebar.error("Blockchain: Disconnected")
except Exception:
    st.sidebar.error("API: Offline")

# -----------------------------------------------------------------------------
# Utility Functions
# -----------------------------------------------------------------------------

def generate_hash(data: str) -> str:
    """Replicate the hashing logic for verification."""
    if data is None:
        return ""
    if not isinstance(data, str):
        data = str(data)
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def get_audit_logs():
    """Fetch logs from the API (which reads from Blockchain)."""
    try:
        response = requests.get(f"{API_URL}/audit-logs")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Failed to fetch logs: {response.text}")
            return []
    except Exception as e:
        st.error(f"Connection error: {e}")
        return []

# -----------------------------------------------------------------------------
# Main View: Audit Logs
# -----------------------------------------------------------------------------

st.header("📋 Live Blockchain Audit Trail")

if st.button("Refresh Logs"):
    st.rerun()

logs = get_audit_logs()

if logs:
    df = pd.DataFrame(logs)
    
    # Format timestamp
    df['timestamp_human'] = df['timestamp'].apply(
        lambda x: datetime.fromtimestamp(x).strftime('%Y-%m-%d %H:%M:%S')
    )
    
    # Reorder columns
    display_cols = ['timestamp_human', 'model', 'user_hash', 'prompt_hash', 'response_hash']
    st.dataframe(df[display_cols], use_container_width=True)
    
    st.markdown(f"**Total Records:** {len(df)}")
else:
    st.info("No audit logs found on the blockchain yet.")

# -----------------------------------------------------------------------------
# Verification Tool
# -----------------------------------------------------------------------------

st.markdown("---")
st.header("🔍 Integrity Verification")
st.markdown("Verify that a specific interaction was logged correctly on the blockchain.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Input Data")
    verify_user_id = st.text_input("User ID")
    verify_prompt = st.text_area("Original Prompt")
    verify_response = st.text_area("AI Response")

with col2:
    st.subheader("Computed Hashes")
    if verify_user_id and verify_prompt and verify_response:
        calc_user_hash = generate_hash(verify_user_id)
        calc_prompt_hash = generate_hash(verify_prompt)
        calc_response_hash = generate_hash(verify_response)
        
        st.code(f"User Hash:     {calc_user_hash}", language="text")
        st.code(f"Prompt Hash:   {calc_prompt_hash}", language="text")
        st.code(f"Response Hash: {calc_response_hash}", language="text")
        
        # Verification Logic
        if logs:
            # Check if this combination exists in the logs
            match = df[
                (df['user_hash'] == calc_user_hash) & 
                (df['prompt_hash'] == calc_prompt_hash) & 
                (df['response_hash'] == calc_response_hash)
            ]
            
            if not match.empty:
                st.success("✅ **VERIFIED**: This interaction exists on the blockchain.")
                st.json(match.iloc[0].to_dict())
            else:
                st.warning("⚠️ **NOT FOUND**: No exact match found on the blockchain.")
        else:
            st.warning("Cannot verify - no logs loaded.")

