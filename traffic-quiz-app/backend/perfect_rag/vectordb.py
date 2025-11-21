"""
Qdrant Vector Database - Store and search embeddings
"""
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct,
    Filter, FieldCondition, MatchValue,
    PayloadSchemaType
)
from typing import List, Dict, Optional


class QdrantVectorDB:
    """Manage Qdrant vector database"""
    
    def __init__(self, url: str, api_key: str, collection_name: str, vector_size: int = 768):
        self.client = QdrantClient(url=url, api_key=api_key)
        self.collection_name = collection_name
        self.vector_size = vector_size
        print(f"✅ Qdrant client initialized: {url}")
    
    def create_collection(self, recreate: bool = False):
        """Create collection with proper configuration"""
        
        # Check if collection exists
        collections = self.client.get_collections().collections
        exists = any(c.name == self.collection_name for c in collections)
        
        if exists:
            if recreate:
                print(f"🗑️  Deleting existing collection: {self.collection_name}")
                self.client.delete_collection(self.collection_name)
            else:
                print(f"✅ Collection already exists: {self.collection_name}")
                return
        
        # Create collection
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=self.vector_size,
                distance=Distance.COSINE
            )
        )
        print(f"✅ Collection created: {self.collection_name}")
        
        # Create payload indexes for filtering
        self.client.create_payload_index(
            collection_name=self.collection_name,
            field_name="doc_type",
            field_schema=PayloadSchemaType.KEYWORD
        )
        
        self.client.create_payload_index(
            collection_name=self.collection_name,
            field_name="keywords",
            field_schema=PayloadSchemaType.KEYWORD
        )
        
        self.client.create_payload_index(
            collection_name=self.collection_name,
            field_name="number",
            field_schema=PayloadSchemaType.INTEGER
        )
        
        print("✅ Payload indexes created: doc_type, keywords, number")
    
    def upload_chunks(self, chunks: List[Dict]):
        """Upload embedded chunks to Qdrant"""
        
        if not chunks:
            print("⚠️  No chunks to upload")
            return
        
        print(f"\n📤 Uploading {len(chunks)} chunks to Qdrant...")
        
        points = []
        for chunk in chunks:
            if 'vector' not in chunk:
                print(f"⚠️  Skipping chunk {chunk['id']} - no vector")
                continue
            
            # Prepare payload
            payload = {
                'id': chunk['id'],
                'number': chunk['number'],
                'doc_type': chunk['doc_type'],
                'doc_type_ar': chunk['doc_type_ar'],
                'description': chunk['description'],
                'text': chunk['text'],
                'keywords': chunk['keywords'],
                'source_file': chunk['source_file']
            }
            
            # Add optional fields
            if chunk.get('penalty'):
                payload['penalty'] = chunk['penalty']
            if chunk.get('procedures'):
                payload['procedures'] = chunk['procedures']
            if chunk.get('classification'):
                payload['classification'] = chunk['classification']
            
            # Create point (use hash of id for unique integer ID)
            point_id = hash(chunk['id']) & 0x7FFFFFFFFFFFFFFF  # Positive int64
            
            points.append(PointStruct(
                id=point_id,
                vector=chunk['vector'],
                payload=payload
            ))
        
        # Upload in batches
        batch_size = 100
        for i in range(0, len(points), batch_size):
            batch = points[i:i + batch_size]
            self.client.upsert(
                collection_name=self.collection_name,
                points=batch
            )
        
        print(f"✅ Successfully uploaded {len(points)} points to Qdrant")
    
    def get_collection_info(self) -> Dict:
        """Get collection statistics"""
        info = self.client.get_collection(self.collection_name)
        return {
            'name': info.config.params.vectors.size,
            'points_count': info.points_count,
            'vectors_count': info.vectors_count,
            'indexed_vectors_count': info.indexed_vectors_count
        }
    
    def search(
        self, 
        query_vector: List[float], 
        limit: int = 5,
        doc_type: Optional[str] = None,
        keyword_filter: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Search with optional filtering
        
        Args:
            query_vector: Query embedding vector
            limit: Number of results
            doc_type: Filter by document type (felony, traffic_violation, etc.)
            keyword_filter: Filter by keywords (must match ANY keyword)
        
        Returns:
            List of search results with score and payload
        """
        
        # Build filter
        query_filter = None
        if doc_type or keyword_filter:
            must_conditions = []
            
            if doc_type:
                must_conditions.append(
                    FieldCondition(
                        key="doc_type",
                        match=MatchValue(value=doc_type)
                    )
                )
            
            if keyword_filter:
                # Match ANY keyword
                from qdrant_client.models import MatchAny
                must_conditions.append(
                    FieldCondition(
                        key="keywords",
                        match=MatchAny(any=keyword_filter)
                    )
                )
            
            query_filter = Filter(must=must_conditions)
        
        # Search
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit,
            query_filter=query_filter
        )
        
        # Format results
        formatted_results = []
        for result in results:
            formatted_results.append({
                'id': result.payload['id'],
                'score': result.score,
                'doc_type': result.payload['doc_type'],
                'doc_type_ar': result.payload['doc_type_ar'],
                'number': result.payload['number'],
                'description': result.payload['description'],
                'penalty': result.payload.get('penalty'),
                'procedures': result.payload.get('procedures'),
                'classification': result.payload.get('classification'),
                'text': result.payload['text'],
                'source_file': result.payload['source_file']
            })
        
        return formatted_results
