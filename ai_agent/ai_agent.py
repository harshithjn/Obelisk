import os
import sys
from typing import List, Dict, Any, Optional

# Add project root to path to ensure imports work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI
from langchain_core.language_models.chat_models import BaseChatModel

# Import mock RAG layer (in a real scenario, this would be a proper dependency injection)
from rag.rag_layer import RAGLayer

class ObeliskAgent:
    """
    Core AI Agent for Obelisk.
    Handles user queries, retrieves context via RAG, and generates responses using an LLM.
    Designed to be deterministic-friendly and audit-ready.
    """

    def __init__(
        self,
        rag_layer: Optional[RAGLayer] = None,
        model_name: str = "gpt-4-turbo",
        temperature: float = 0.0,
        openai_api_key: Optional[str] = None
    ):
        """
        Initialize the Obelisk Agent.

        Args:
            rag_layer: Instance of RAGLayer. If None, a default instance is created.
            model_name: Name of the LLM model to use.
            temperature: Temperature for the LLM (0.0 for deterministic-friendly behavior).
            openai_api_key: OpenAI API key. If None, looks for OPENAI_API_KEY env var.
        """
        self.rag_layer = rag_layer if rag_layer else RAGLayer()
        self.model_name = model_name
        self.temperature = temperature
        self.model_version = "v1.0" # This could be dynamic based on the actual model details

        # Initialize LLM
        # Note: In a production environment, we might want to support multiple providers.
        # Here we default to OpenAI via LangChain.
        api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        
        if not api_key:
             # Fallback for demonstration if no key is present (returns a mock response)
             # This ensures the code is runnable without immediate API key setup
             print("Warning: OPENAI_API_KEY not found. Using a mock LLM for demonstration.")
             self.llm = None
        else:
            self.llm = ChatOpenAI(
                model=model_name,
                temperature=temperature,
                openai_api_key=api_key
            )

        # Define the prompt template
        self.prompt = ChatPromptTemplate.from_template(
            """You are an intelligent assistant for the Obelisk blockchain governance platform.
            Answer the user's question based ONLY on the following context.
            If the answer is not in the context, say "I don't have enough information to answer that."

            Context:
            {context}

            User Question: {question}
            """
        )

    def _format_docs(self, docs: List[Dict[str, str]]) -> str:
        """Format retrieved documents for the prompt."""
        return "\n\n".join([d.get("content", "") for d in docs])

    def process_query(self, user_id: str, query: str) -> Dict[str, Any]:
        """
        Process a user query: retrieve docs, generate response, and return structured output.
        This function is designed to be called by a FastAPI endpoint.

        Args:
            user_id: ID of the user making the request.
            query: The user's question.

        Returns:
            Dictionary containing response, documents used, and model metadata.
        """
        # ---------------------------------------------------------
        # Step 1: Context Retrieval (RAG)
        # ---------------------------------------------------------
        # We query the RAG layer to get relevant documents based on the user's input.
        # This ensures the LLM has grounded information to answer the question.
        docs = self.rag_layer.retrieve(query)
        
        # Extract document IDs immediately for downstream audit logging.
        # This is critical for the "Traceability" requirement of Obelisk.
        doc_ids = [doc.get("id") for doc in docs]
        
        # ---------------------------------------------------------
        # Step 2: Response Generation (LLM)
        # ---------------------------------------------------------
        # Format the retrieved documents into a single context string.
        context_text = self._format_docs(docs)
        
        if self.llm:
            # Construct the LangChain processing chain:
            # Inputs -> Prompt -> LLM -> Output Parser
            # We use a deterministic-friendly temperature (default 0.0) to ensure consistency.
            chain = (
                {"context": lambda x: context_text, "question": lambda x: query}
                | self.prompt
                | self.llm
                | StrOutputParser()
            )
            response_text = chain.invoke(query)
        else:
            # Fallback mechanism if no LLM provider is configured (e.g. missing API key).
            # This allows the system to remain functional (albeit with mock data) for testing.
            response_text = f"Mock response based on {len(docs)} documents. Context included: {docs[0]['content'] if docs else 'None'}"

        # ---------------------------------------------------------
        # Step 3: Result Formatting
        # ---------------------------------------------------------
        # Construct the final output dictionary.
        # We deliberately exclude hashing and blockchain logic here as per the
        # "Clear function boundaries" requirement. That logic belongs in the
        # orchestration layer or audit service.
        result = {
            "response": response_text,
            "documents_used": doc_ids,
            "model_name": self.model_name,
            "model_version": self.model_version
        }
        
        return result

# Simple entry point for testing
if __name__ == "__main__":
    agent = ObeliskAgent()
    sample_query = "What is Obelisk?"
    output = agent.process_query("user_123", sample_query)
    import json
    print(json.dumps(output, indent=2))
