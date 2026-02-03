# Obelisk: Blockchain-Based AI Governance Framework

Obelisk is an enterprise-grade AI governance system that ensures the integrity and auditability of AI interactions using blockchain technology.

## Architecture

1.  **AI Agent**: Deterministic RAG-based agent using LangChain.
2.  **RAG Layer**: Document retrieval using ChromaDB and SentenceTransformers.
3.  **Audit Logger**: Hashes sensitive data (SHA-256) and prepares immutable records.
4.  **Blockchain**: Ethereum-based smart contract (Solidity) for storing audit logs.
5.  **API**: FastAPI backend exposing agent and audit endpoints.
6.  **Dashboard**: Streamlit UI for visualization and integrity verification.

## Prerequisites

- Python 3.10+
- Ganache (Local Blockchain) running on `http://127.0.0.1:8545`

## Installation

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Setup**:
    - Set `OPENAI_API_KEY` for the AI Agent (optional, will mock if missing).
    - Ensure Ganache is running.

## Running the System

### 1. Deploy Smart Contract
First, deploy the AuditLogger contract to your local blockchain.
```bash
python3 deploy.py
```
This generates `contract_address.txt`.

### 2. Start the API Server
Run the FastAPI backend.
```bash
uvicorn main:app --reload
```
API docs available at: `http://127.0.0.1:8000/docs`

### 3. Start the Dashboard
Launch the Streamlit dashboard in a separate terminal.
```bash
streamlit run dashboard/dashboard.py
```
Access at: `http://localhost:8501`

### 4. Run Integration Tests
Verify the full flow.
```bash
python3 tests/integration_test.py
```

## API Endpoints

-   `POST /query`: Submit a query to the AI Agent.
    -   Body: `{"user_id": "string", "query": "string"}`
-   `GET /audit-logs`: Retrieve all audit logs from the blockchain.

## Directory Structure

-   `ai_agent/`: Core agent logic.
-   `rag/`: RAG retrieval system.
-   `audit_logger/`: Hashing and audit record creation.
-   `blockchain/`: Smart contracts and Web3 integration.
-   `dashboard/`: Streamlit UI.
-   `tests/`: Unit and integration tests.
