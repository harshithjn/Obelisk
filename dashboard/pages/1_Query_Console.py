import streamlit as st
import requests
import json

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Query Console", layout="wide")

st.markdown("## Query Execution Console")
st.markdown("Execute queries against the Obelisk AI Agent. All interactions are logged to the blockchain.")

with st.form("query_form"):
    col1, col2 = st.columns([1, 3])
    with col1:
        user_id = st.text_input("User Identifier", value="admin_user")
        model_select = st.selectbox("Model Version", ["gpt-4-turbo", "gpt-3.5-turbo"], index=0)
    with col2:
        query_input = st.text_area("Query Parameters", height=100, help="Enter the natural language query for the agent.")
    
    submitted = st.form_submit_button("Execute Query")

if submitted:
    if not query_input:
        st.error("Query parameters cannot be empty.")
    else:
        with st.spinner("Processing request..."):
            try:
                payload = {"user_id": user_id, "query": query_input}
                resp = requests.post(f"{API_URL}/query", json=payload)
                
                if resp.status_code == 200:
                    data = resp.json()
                    
                    st.success("Query Executed Successfully")
                    
                    st.markdown("### Response Data")
                    st.text_area("AI Response", value=data['response'], height=150, disabled=True)
                    
                    st.markdown("### Metadata & Audit Trail")
                    col_meta1, col_meta2 = st.columns(2)
                    with col_meta1:
                        st.json(data['audit_record'])
                    with col_meta2:
                        st.markdown("**Referenced Documents**")
                        st.dataframe(data['documents_used'], use_container_width=True)
                        
                else:
                    st.error(f"Execution Error: {resp.text}")
            except Exception as e:
                st.error(f"System Error: {e}")
