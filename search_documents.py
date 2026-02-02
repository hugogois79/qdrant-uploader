#!/usr/bin/env python3
"""
Search documents in Qdrant vector database
Usage: python search_documents.py <query> [--limit 5]
"""
import sys
import os
import argparse

try:
    from qdrant_client import QdrantClient
    import openai
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("Install with: pip install qdrant-client openai")
    sys.exit(1)

# Configuração padrão
DEFAULT_QDRANT_URL = "https://qdrant.robsonway.com"
DEFAULT_API_KEY = "Good4540AL"
DEFAULT_COLLECTION = "familia_costa"

def generate_embedding(query, api_key=None):
    """Generate embedding for search query"""
    openai_api_key = api_key or os.environ.get('OPENAI_API_KEY')
    if not openai_api_key:
        raise ValueError("OpenAI API key required. Set OPENAI_API_KEY env var or pass --openai-key")
    
    client = openai.OpenAI(api_key=openai_api_key)
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    )
    return response.data[0].embedding

def search_documents(query, limit=5, collection=None, qdrant_url=None, 
                     api_key=None, openai_key=None):
    """Search documents in Qdrant"""
    
    # Config
    url = qdrant_url or os.environ.get('QDRANT_URL', DEFAULT_QDRANT_URL)
    key = api_key or os.environ.get('QDRANT_API_KEY', DEFAULT_API_KEY)
    coll = collection or os.environ.get('QDRANT_COLLECTION', DEFAULT_COLLECTION)
    
    # Connect
    client = QdrantClient(url=url, api_key=key)
    
    # Generate embedding for query
    print(f"🔍 Generating embedding for query...")
    query_vector = generate_embedding(query, openai_key)
    
    # Search
    print(f"🔎 Searching in collection '{coll}'...\n")
    results = client.search(
        collection_name=coll,
        query_vector=query_vector,
        limit=limit
    )
    
    # Display results
    for i, result in enumerate(results, 1):
        payload = result.payload
        print(f"--- Result {i} (Score: {result.score:.4f}) ---")
        print(f"Source: {payload.get('source', 'unknown')}")
        print(f"Chunk: {payload.get('chunk_index', 0) + 1}/{payload.get('total_chunks', 1)}")
        print(f"Text: {payload.get('text', 'No text')[:300]}...")
        print()
    
    return results

def main():
    parser = argparse.ArgumentParser(description='Search documents in Qdrant')
    parser.add_argument('query', help='Search query')
    parser.add_argument('--limit', '-l', type=int, default=5,
                        help='Number of results (default: 5)')
    parser.add_argument('--collection', '-c', default=DEFAULT_COLLECTION,
                        help=f'Qdrant collection name (default: {DEFAULT_COLLECTION})')
    parser.add_argument('--qdrant-url', '-u', default=DEFAULT_QDRANT_URL,
                        help=f'Qdrant URL (default: {DEFAULT_QDRANT_URL})')
    parser.add_argument('--api-key', '-k', default=DEFAULT_API_KEY,
                        help='Qdrant API key')
    parser.add_argument('--openai-key', '-o', help='OpenAI API key')
    
    args = parser.parse_args()
    
    try:
        search_documents(
            query=args.query,
            limit=args.limit,
            collection=args.collection,
            qdrant_url=args.qdrant_url,
            api_key=args.api_key,
            openai_key=args.openai_key
        )
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
