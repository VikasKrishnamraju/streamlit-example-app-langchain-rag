"""
Custom LiteLLM Embeddings wrapper for LangChain
"""
import os
from typing import List
import litellm
from langchain_core.embeddings import Embeddings


class LiteLLMEmbeddings(Embeddings):
    """Custom LiteLLM embeddings using internal endpoint"""
    
    def __init__(self, model: str = "text-embedding-3-small"):
        # Set up environment for LiteLLM
        os.environ["OPENAI_API_KEY"] = ""
        self.model = model
        self.api_base = "https://litellm.int.thomsonreuters.com"
        
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents"""
        try:
            response = litellm.embedding(
                model=self.model,
                input=texts,
                api_base=self.api_base
            )
            return [item['embedding'] for item in response['data']]
        except Exception as e:
            print(f"Error in embed_documents: {e}")
            # Fallback: return dummy embeddings with consistent dimensions
            return [[0.0] * 1536 for _ in texts]  # 1536 for text-embedding-3-small
    
    def embed_query(self, text: str) -> List[float]:
        """Embed a single query"""
        try:
            response = litellm.embedding(
                model=self.model,
                input=[text],
                api_base=self.api_base
            )
            return response['data'][0]['embedding']
        except Exception as e:
            print(f"Error in embed_query: {e}")
            # Fallback: return dummy embedding
            return [0.0] * 1536  # 1536 for text-embedding-3-small