import streamlit as st
import hashlib
import requests
import pandas as pd

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Verification", layout="wide")

def generate_hash(data: str) -> str:
    if data is None:
        return ""
    if not isinstance(data, str):
        data = str(data)
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

st.markdown("## Cryptographic Verification")
st.markdown("Verify the integrity of off-chain data against the on-chain registry.")

col_input, col_output = st.columns(2)

with col_input:
    st.markdown("### Input Parameters")
    verify_user_id = st.text_input("User ID", help="The exact user ID used in the transaction.")
    verify_prompt = st.text_area("Original Prompt", height=150, help="The exact prompt text.")
    verify_response = st.text_area("System Response", height=150, help="The exact response text returned by the system.")

with col_output:
    st.markdown("### Computed Hashes (SHA-256)")
    
    if verify_user_id and verify_prompt and verify_response:
        calc_user_hash = generate_hash(verify_user_id)
        calc_prompt_hash = generate_hash(verify_prompt)
        calc_response_hash = generate_hash(verify_response)
        
        st.text_input("User Hash", value=calc_user_hash, disabled=True)
        st.text_input("Prompt Hash", value=calc_prompt_hash, disabled=True)
        st.text_input("Response Hash", value=calc_response_hash, disabled=True)
        
        st.markdown("### Verification Status")
        
        if st.button("Verify Against Registry"):
            try:
                # Fetch logs to compare
                # In a real production system, we would have a specific endpoint to verify hash existence
                # rather than downloading all logs.
                response = requests.get(f"{API_URL}/audit-logs")
                if response.status_code == 200:
                    logs = response.json()
                    df = pd.DataFrame(logs)
                    
                    match = df[
                        (df['user_hash'] == calc_user_hash) & 
                        (df['prompt_hash'] == calc_prompt_hash) & 
                        (df['response_hash'] == calc_response_hash)
                    ]
                    
                    if not match.empty:
                        st.success("VERIFIED: Record exists in immutable ledger.")
                        st.json(match.iloc[0].to_dict())
                    else:
                        st.error("FAILED: No matching record found in ledger.")
                else:
                    st.error("Registry Connection Failed")
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.info("Enter all input parameters to generate hashes.")
