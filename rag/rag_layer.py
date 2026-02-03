from typing import List, Dict

class RAGLayer:
    """
    Mock RAG Layer for Obelisk.
    In a real implementation, this would connect to a vector database (e.g., Chroma, Pinecone)
    and retrieve relevant documents.
    """
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, str]]:
        """
        Retrieve relevant documents based on the query.
        
        Args:
            query: The user query.
            top_k: Number of documents to retrieve.
            
        Returns:
            List of dictionaries containing document content and metadata.
        """
        # Mock response
        return [
            {"id": "doc_1", "content": "Obelisk is a blockchain-based AI governance framework."},
            {"id": "doc_2", "content": "It ensures transparency and accountability in AI systems."},
            {"id": "doc_3", "content": "Audit logs are stored immutably on the blockchain."}
        ][:top_k]
