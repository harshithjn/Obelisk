import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from .hasher import generate_hash

@dataclass
class AuditRecord:
    """
    Schema for the audit record before blockchain submission.
    """
    prompt_hash: str
    response_hash: str
    user_hash: str
    model: str
    timestamp: float
    documents_used: List[str]

class AuditLogger:
    """
    Responsible for assembling the audit record.
    """
    
    @staticmethod
    def create_audit_record(
        user_id: str,
        prompt: str,
        response: str,
        model: str,
        documents_used: List[str],
        timestamp: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Assembles a complete audit record with hashed sensitive data.
        
        Args:
            user_id: The identifier of the user.
            prompt: The user's input query.
            response: The AI's generated response.
            model: The name of the model used.
            documents_used: List of document IDs used for retrieval.
            timestamp: Optional timestamp. Defaults to current time.
            
        Returns:
            A dictionary representing the audit record.
        """
        if timestamp is None:
            timestamp = time.time()
            
        record = AuditRecord(
            prompt_hash=generate_hash(prompt),
            response_hash=generate_hash(response),
            user_hash=generate_hash(user_id),
            model=model,
            timestamp=timestamp,
            documents_used=documents_used
        )
        
        return asdict(record)
