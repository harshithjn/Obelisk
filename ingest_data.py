import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from rag.rag import RAGSystem

def ingest_data():
    print("🔄 Initializing RAG System...")
    rag = RAGSystem(persist_directory="./chroma_db")
    
    data_dir = "./data"
    files = [f for f in os.listdir(data_dir) if f.endswith('.txt') or f.endswith('.pdf')]
    
    if not files:
        print("⚠️ No files found in ./data directory.")
        return

    print(f"📂 Found {len(files)} documents to ingest.")
    
    for file in files:
        file_path = os.path.join(data_dir, file)
        print(f"📄 Ingesting: {file}...")
        try:
            rag.ingest_document(file_path)
            print(f"✅ Successfully ingested {file}")
        except Exception as e:
            print(f"❌ Failed to ingest {file}: {e}")
            
    print("\n🎉 Ingestion Complete! The AI Agent now has access to this financial data.")

if __name__ == "__main__":
    ingest_data()
