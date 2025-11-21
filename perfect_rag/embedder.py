"""
Gemini Embedder - Generate embeddings using Gemini text-embedding-004
"""
import google.generativeai as genai
from typing import List, Dict
import time
from tqdm import tqdm


class GeminiEmbedder:
    """Generate embeddings using Gemini API"""
    
    def __init__(self, api_key: str, model: str = "models/text-embedding-004"):
        genai.configure(api_key=api_key)
        self.model = model
        print(f"✅ Gemini embedder initialized with model: {model}")
    
    def embed_documents(self, chunks: List[Dict], batch_size: int = 10) -> List[Dict]:
        """
        Generate embeddings for all chunks
        
        Args:
            chunks: List of chunk dictionaries with 'text' field
            batch_size: Number of chunks to process at once
        
        Returns:
            List of chunks with 'vector' field added
        """
        print(f"\n📊 Generating embeddings for {len(chunks)} chunks...")
        
        for i in tqdm(range(0, len(chunks), batch_size), desc="Embedding batches"):
            batch = chunks[i:i + batch_size]
            
            for chunk in batch:
                try:
                    result = genai.embed_content(
                        model=self.model,
                        content=chunk['text'],
                        task_type="retrieval_document",
                        output_dimensionality=768
                    )
                    chunk['vector'] = result['embedding']
                    
                except Exception as e:
                    print(f"\n❌ Error embedding chunk {chunk['id']}: {e}")
                    # Skip this chunk
                    continue
            
            # Rate limiting - be nice to API
            time.sleep(0.5)
        
        # Filter out chunks without vectors
        embedded_chunks = [c for c in chunks if 'vector' in c]
        print(f"✅ Successfully embedded {len(embedded_chunks)}/{len(chunks)} chunks")
        
        return embedded_chunks
    
    def embed_query(self, query: str) -> List[float]:
        """
        Generate embedding for a search query
        
        Args:
            query: Search query text
        
        Returns:
            Embedding vector
        """
        try:
            result = genai.embed_content(
                model=self.model,
                content=query,
                task_type="retrieval_query",
                output_dimensionality=768
            )
            return result['embedding']
        except Exception as e:
            print(f"❌ Error embedding query: {e}")
            raise
