import os
import uuid
import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import SentenceTransformer
import pypdf

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Document:
    """
    Represents a document in the Obelisk system.
    """
    doc_id: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)

class DocumentLoader:
    """
    Handles loading of documents from various sources.
    Supported formats: Text files (.txt), PDFs (.pdf)
    """
    
    @staticmethod
    def load_file(file_path: str) -> List[Document]:
        """
        Load a single file and return a list of Documents (chunks or full text).
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == ".txt":
            return DocumentLoader._load_text(file_path)
        elif file_ext == ".pdf":
            return DocumentLoader._load_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")

    @staticmethod
    def _load_text(file_path: str) -> List[Document]:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Simple strategy: treat whole file as one doc for now, 
        # or implement chunking if needed. 
        # For enterprise docs, we often want chunking.
        # Let's do a simple chunking by paragraphs for demonstration.
        chunks = [c.strip() for c in content.split('\n\n') if c.strip()]
        
        docs = []
        for i, chunk in enumerate(chunks):
            doc_id = f"{os.path.basename(file_path)}_chunk_{i}"
            docs.append(Document(
                doc_id=doc_id,
                content=chunk,
                metadata={"source": file_path, "type": "text"}
            ))
        return docs

    @staticmethod
    def _load_pdf(file_path: str) -> List[Document]:
        docs = []
        try:
            reader = pypdf.PdfReader(file_path)
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    doc_id = f"{os.path.basename(file_path)}_page_{i+1}"
                    docs.append(Document(
                        doc_id=doc_id,
                        content=text,
                        metadata={"source": file_path, "type": "pdf", "page": i+1}
                    ))
        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {e}")
            raise
            
        return docs

class RAGSystem:
    """
    Retrieval-Augmented Generation (RAG) Layer for Obelisk.
    Handles document ingestion and retrieval using ChromaDB and SentenceTransformers.
    """
    
    def __init__(self, persist_directory: str = "./chroma_db", collection_name: str = "obelisk_docs"):
        """
        Initialize the RAG system with ChromaDB.
        """
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # specific embedding function using sentence-transformers
        # 'all-MiniLM-L6-v2' is a good balance of speed and performance
        self.embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_func,
            metadata={"hnsw:space": "cosine"} # Cosine similarity
        )
        logger.info(f"Initialized RAG System with collection: {collection_name}")

    def ingest_document(self, file_path: str):
        """
        Load and ingest a document into the vector store.
        """
        try:
            docs = DocumentLoader.load_file(file_path)
            if not docs:
                logger.warning(f"No content extracted from {file_path}")
                return

            ids = [d.doc_id for d in docs]
            documents = [d.content for d in docs]
            metadatas = [d.metadata for d in docs]

            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
            logger.info(f"Ingested {len(docs)} chunks from {file_path}")
            
        except Exception as e:
            logger.error(f"Failed to ingest {file_path}: {e}")
            raise

    def retrieve_docs(self, query: str, top_k: int = 3) -> List[Document]:
        """
        Retrieve relevant documents based on the query.
        
        Args:
            query: The search query string.
            top_k: Number of results to return.
            
        Returns:
            List of Document objects with content and metadata.
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        # Parse results back into Document objects
        retrieved_docs = []
        if results['ids']:
            # Chroma returns lists of lists (one list per query)
            ids = results['ids'][0]
            contents = results['documents'][0]
            metadatas = results['metadatas'][0]
            
            for doc_id, content, metadata in zip(ids, contents, metadatas):
                retrieved_docs.append(Document(
                    doc_id=doc_id,
                    content=content,
                    metadata=metadata
                ))
                
        return retrieved_docs

    def clear_database(self):
        """
        Clear all documents from the collection. Useful for testing.
        """
        # Note: Chroma's delete without filter might not delete everything in some versions,
        # but deleting the collection and recreating is safer.
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.create_collection(
            name=self.collection.name,
            embedding_function=self.embedding_func
        )

# Example usage
if __name__ == "__main__":
    # Create a dummy file for testing
    with open("test_policy.txt", "w") as f:
        f.write("Obelisk AI Policy\n\nAll AI interactions must be audited.\n\nData privacy is paramount.")

    rag = RAGSystem(persist_directory="./test_chroma_db")
    rag.ingest_document("test_policy.txt")
    
    results = rag.retrieve_docs("must be audited")
    for doc in results:
        print(f"ID: {doc.doc_id}")
        print(f"Content: {doc.content}")
        print("-" * 20)
        
    # Cleanup
    if os.path.exists("test_policy.txt"):
        os.remove("test_policy.txt")
