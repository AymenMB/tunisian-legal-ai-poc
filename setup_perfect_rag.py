"""
Setup Perfect RAG System
1. Chunk all markdown files
2. Generate embeddings
3. Upload to Qdrant
4. Test with sample queries
"""
import json
from perfect_rag import (
    PerfectChunker,
    GeminiEmbedder,
    QdrantVectorDB,
    HybridSearch,
    FILES_CONFIG,
    DATA_DIR,
    GEMINI_API_KEY,
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION,
    QDRANT_URL,
    QDRANT_API_KEY,
    COLLECTION_NAME
)


def main():
    print("="*80)
    print("🚀 PERFECT RAG SYSTEM SETUP")
    print("="*80)
    
    # Step 1: Chunk all files
    print("\n📄 STEP 1: Chunking markdown files...")
    chunker = PerfectChunker(DATA_DIR)
    chunks = chunker.chunk_all_files(FILES_CONFIG)
    
    if not chunks:
        print("❌ No chunks extracted! Exiting.")
        return
    
    # Save chunks for inspection
    with open('perfect_chunks.json', 'w', encoding='utf-8') as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    print(f"✅ Chunks saved to perfect_chunks.json")
    
    # Print statistics
    doc_types = {}
    for chunk in chunks:
        dtype = chunk['doc_type']
        doc_types[dtype] = doc_types.get(dtype, 0) + 1
    
    print("\n📊 Chunks by type:")
    for dtype, count in doc_types.items():
        print(f"  - {dtype}: {count}")
    
    # Step 2: Generate embeddings
    print("\n🤖 STEP 2: Generating embeddings...")
    embedder = GeminiEmbedder(GEMINI_API_KEY, EMBEDDING_MODEL)
    embedded_chunks = embedder.embed_documents(chunks, batch_size=10)
    
    if not embedded_chunks:
        print("❌ No embeddings generated! Exiting.")
        return
    
    # Step 3: Create collection and upload
    print("\n☁️  STEP 3: Setting up Qdrant...")
    vectordb = QdrantVectorDB(
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        collection_name=COLLECTION_NAME,
        vector_size=EMBEDDING_DIMENSION
    )
    
    vectordb.create_collection(recreate=True)
    vectordb.upload_chunks(embedded_chunks)
    
    # Get collection info
    info = vectordb.get_collection_info()
    print(f"\n✅ Collection Info:")
    print(f"  - Points: {info['points_count']}")
    print(f"  - Vectors: {info['vectors_count']}")
    
    # Step 4: Test with sample queries
    print("\n🧪 STEP 4: Testing with sample queries...")
    search = HybridSearch(embedder, vectordb)
    
    test_queries = [
        "ماذا يحدث عندما لم أقف في إشارات الوقوف؟",
        "ماذا يحدث عند المجاوزة الممنوعة؟",
        "ماذا يحدث عند السير في الاتجاه المعاكس؟",
        "السياقة تحت تأثير حالة كحولية",
        "تجاوز السرعة القصوى"
    ]
    
    for query in test_queries:
        print(f"\n{'='*80}")
        print(f"🔍 Query: {query}")
        print(f"{'='*80}")
        
        result = search.search(query, limit=3)
        
        print(f"📌 Keywords: {', '.join(result['query_keywords'])}")
        if result['detected_type']:
            print(f"📂 Detected Type: {result['detected_type_ar']} ({result['detected_type']})")
        
        print(f"\n🎯 Top {len(result['results'])} Results:")
        for i, res in enumerate(result['results'], 1):
            print(f"\n{i}. {res['id']} (score: {res['score']:.3f}, kw_matches: {res['keyword_matches']})")
            print(f"   النوع: {res['doc_type_ar']}")
            print(f"   الوصف: {res['description'][:100]}...")
            if res['penalty']:
                print(f"   العقوبة: {res['penalty'][:100]}...")
            if res['procedures']:
                print(f"   الإجراءات: {len(res['procedures'])} إجراء")
    
    print("\n" + "="*80)
    print("✅ PERFECT RAG SETUP COMPLETE!")
    print("="*80)
    print(f"\n📊 Summary:")
    print(f"  - Total chunks: {len(embedded_chunks)}")
    print(f"  - Collection: {COLLECTION_NAME}")
    print(f"  - Embedding model: {EMBEDDING_MODEL}")
    print(f"  - Vector dimension: {EMBEDDING_DIMENSION}")
    print(f"\n🎉 Your RAG system is ready to use!")


if __name__ == "__main__":
    main()
