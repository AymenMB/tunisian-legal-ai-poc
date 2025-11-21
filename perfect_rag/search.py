"""
Hybrid Search - Combine semantic search with keyword matching
"""
from typing import List, Dict, Optional
import re
from .embedder import GeminiEmbedder
from .vectordb import QdrantVectorDB


class HybridSearch:
    """Smart hybrid search combining semantic + keyword matching"""
    
    def __init__(self, embedder: GeminiEmbedder, vectordb: QdrantVectorDB):
        self.embedder = embedder
        self.vectordb = vectordb
        
        # Keyword patterns for document type detection
        self.type_keywords = {
            'license_suspension': [
                'سحب', 'رخصة', 'كحول', 'كحولية', 'إيقاف رخصة',
                'تعليق رخصة', 'سحب الرخصة'
            ],
            'felony': [
                'جنحة', 'جناية', 'سجن', 'قتل', 'جرح', 'فرار',
                'المجاوزة الممنوعة', 'الاتجاه المعاكس', 'إشارات الوقوف',
                'علامات الوقوف', 'عدم احترام', 'حادث مرور', 'خمسين',
                'بخمسين', '50', 'كلم'
            ],
            'road_property_crime': [
                'الملك العام', 'اعتداء', 'تهشيم', 'إلصاق', 'وقوف العربات',
                'فواضل', 'نفايات', 'عمود', 'إشهار'
            ]
        }
        
        print("✅ Hybrid search initialized")
    
    def _detect_doc_type(self, query: str) -> Optional[str]:
        """Detect document type from query keywords"""
        query_lower = query.lower()
        
        for doc_type, keywords in self.type_keywords.items():
            for keyword in keywords:
                if keyword in query_lower:
                    return doc_type
        
        return None
    
    def _extract_query_keywords(self, query: str) -> List[str]:
        """Extract Arabic keywords from query"""
        # Extract Arabic words (3+ chars)
        words = re.findall(r'[\u0600-\u06FF]{3,}', query)
        
        # Remove duplicates and common stop words
        stop_words = {'في', 'من', 'الى', 'على', 'عند', 'هذا', 'ذلك', 'التي', 'الذي'}
        keywords = [w for w in set(words) if w not in stop_words]
        
        return keywords
    
    def search(
        self,
        query: str,
        limit: int = 5,
        auto_detect_type: bool = True,
        force_doc_type: Optional[str] = None
    ) -> Dict:
        """
        Hybrid search with automatic type detection
        
        Args:
            query: Search query in Arabic
            limit: Number of results
            auto_detect_type: Automatically detect document type from query
            force_doc_type: Override auto-detection with specific type
        
        Returns:
            Dict with results and metadata
        """
        
        # 1. Extract keywords from query
        query_keywords = self._extract_query_keywords(query)
        
        # 2. Detect document type
        detected_type = None
        if force_doc_type:
            detected_type = force_doc_type
        elif auto_detect_type:
            detected_type = self._detect_doc_type(query)
        
        # 3. Generate query embedding
        query_vector = self.embedder.embed_query(query)
        
        # 4. Search with filtering
        results = self.vectordb.search(
            query_vector=query_vector,
            limit=limit * 2,  # Get more results for re-ranking
            doc_type=detected_type,
            keyword_filter=query_keywords if query_keywords else None
        )
        
        # 5. Re-rank by keyword matching
        for result in results:
            # Count keyword matches in text
            result_keywords = set(result.get('text', '').lower().split())
            matches = sum(1 for kw in query_keywords if kw.lower() in result_keywords)
            
            # Boost score based on keyword matches
            keyword_boost = matches * 0.1
            result['keyword_matches'] = matches
            result['original_score'] = result['score']
            result['score'] = result['score'] + keyword_boost
        
        # 6. Sort by boosted score and limit
        results = sorted(results, key=lambda x: x['score'], reverse=True)[:limit]
        
        return {
            'query': query,
            'query_keywords': query_keywords,
            'detected_type': detected_type,
            'detected_type_ar': self._get_type_ar(detected_type),
            'results': results,
            'total_results': len(results)
        }
    
    def _get_type_ar(self, doc_type: Optional[str]) -> Optional[str]:
        """Get Arabic name for document type"""
        type_map = {
            'felony': 'جنحة أو جناية',
            'traffic_violation': 'مخالفة مرورية',
            'license_suspension': 'حالة سحب رخصة',
            'road_property_crime': 'جريمة اعتداء على الملك العام'
        }
        return type_map.get(doc_type) if doc_type else None
