import streamlit as st

st.set_page_config(
    page_title="Obelisk Governance",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enterprise CSS
st.markdown("""
<style>
    .reportview-container {
        background: #f0f2f6;
    }
    .main-header {
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        font-weight: 700;
        color: #0f172a;
    }
    .metric-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 4px;
        padding: 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .stButton>button {
        background-color: #0f172a;
        color: white;
        border-radius: 4px;
        border: none;
        padding: 10px 24px;
        font-weight: 500;
    }
    .stButton>button:hover {
        background-color: #1e293b;
    }
    h1, h2, h3 {
        color: #1e293b;
    }
    .sidebar-content {
        background-color: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

st.title("System Overview")
st.markdown("### Obelisk Blockchain Governance Platform")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="System Status", value="Operational")
with col2:
    st.metric(label="Active Nodes", value="4")
with col3:
    st.metric(label="Pending Audits", value="0")

st.markdown("---")

st.info("Select a module from the sidebar to proceed.")
st.markdown("""
**Available Modules:**
- **Query Console**: Execute high-level AI queries against the RAG knowledge base.
- **Audit Logs**: Inspect the immutable ledger of all system interactions.
- **Integrity Verification**: Cryptographically verify record authenticity.
""")
