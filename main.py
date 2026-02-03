import os
import time
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ai_agent.ai_agent import ObeliskAgent
from audit_logger.audit_logger import AuditLogger
from blockchain.blockchain import BlockchainManager

# Initialize FastAPI app
app = FastAPI(title="Obelisk AI Governance API", version="1.0")

# -----------------------------------------------------------------------------
# Dependency Initialization
# -----------------------------------------------------------------------------

# Initialize AI Agent
# In production, API key should be securely loaded
agent = ObeliskAgent()

# Initialize Blockchain Manager
# We try to read the deployed contract address from file
CONTRACT_ADDRESS_FILE = "contract_address.txt"
contract_address = None

if os.path.exists(CONTRACT_ADDRESS_FILE):
    with open(CONTRACT_ADDRESS_FILE, "r") as f:
        contract_address = f.read().strip()
    print(f"Loaded contract address: {contract_address}")
else:
    print("Warning: Contract address file not found. Blockchain writes will fail.")

# Initialize BlockchainManager with local Ganache
try:
    blockchain_manager = BlockchainManager(
        rpc_url="http://127.0.0.1:8545",
        contract_address=contract_address
    )
except Exception as e:
    print(f"Error initializing BlockchainManager: {e}")
    blockchain_manager = None

# -----------------------------------------------------------------------------
# Data Models
# -----------------------------------------------------------------------------

class QueryRequest(BaseModel):
    user_id: str
    query: str

class QueryResponse(BaseModel):
    response: str
    documents_used: List[str]
    tx_hash: Optional[str] = None
    audit_record: dict

class AuditLogEntry(BaseModel):
    prompt_hash: str
    response_hash: str
    user_hash: str
    model: str
    timestamp: float

# -----------------------------------------------------------------------------
# API Endpoints
# -----------------------------------------------------------------------------

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a user query through the Obelisk AI Agent.
    1. Agent retrieves docs (RAG) and generates response.
    2. Audit Logger creates a record with hashes.
    3. Record is written to Blockchain.
    """
    try:
        # Step 1: Process with AI Agent
        result = agent.process_query(request.user_id, request.query)
        
        response_text = result["response"]
        doc_ids = result["documents_used"]
        model_name = result["model"]
        
        # Step 2: Create Audit Record
        audit_record = AuditLogger.create_audit_record(
            user_id=request.user_id,
            prompt=request.query,
            response=response_text,
            model=model_name,
            documents_used=doc_ids
        )
        
        # Step 3: Write to Blockchain
        tx_hash = None
        if blockchain_manager and blockchain_manager.contract:
            try:
                tx_hash = blockchain_manager.write_audit_log(audit_record)
            except Exception as e:
                print(f"Blockchain write failed: {e}")
                # We continue even if blockchain fails, but flag it? 
                # In strict mode, we might want to fail the request.
                # For now, we return None as tx_hash.
        
        return QueryResponse(
            response=response_text,
            documents_used=doc_ids,
            tx_hash=tx_hash,
            audit_record=audit_record
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/audit-logs", response_model=List[AuditLogEntry])
async def get_audit_logs():
    """
    Retrieve audit logs directly from the Blockchain.
    """
    if not blockchain_manager or not blockchain_manager.contract:
        raise HTTPException(status_code=503, detail="Blockchain connection unavailable")
    
    try:
        logs = blockchain_manager.read_audit_logs()
        # Convert to Pydantic models
        return [
            AuditLogEntry(
                prompt_hash=log['prompt_hash'],
                response_hash=log['response_hash'],
                user_hash=log['user_hash'],
                model=log['model'],
                timestamp=float(log['timestamp'])
            ) for log in logs
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {
        "message": "Welcome to Obelisk AI Governance API",
        "docs_url": "/docs",
        "frontend_url": "http://localhost:8501 (Streamlit Dashboard)"
    }

@app.get("/health")
async def health_check():
    return {"status": "ok", "blockchain_connected": blockchain_manager is not None and blockchain_manager.contract is not None}
