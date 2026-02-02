#!/usr/bin/env python3
"""
Upload documents to Qdrant vector database
Usage: python upload_document.py <file_path> [--collection <name>] [--metadata key=value]
"""
import sys
import os
import argparse
import hashlib
from pathlib import Path

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import PointStruct
    import openai
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("Install with: pip install qdrant-client openai PyPDF2 python-docx")
    sys.exit(1)

# Configuração padrão
DEFAULT_QDRANT_URL = "https://qdrant.robsonway.com"
DEFAULT_API_KEY = "Good4540AL"
DEFAULT_COLLECTION = "familia_costa"

def extract_text_from_pdf(filepath):
    """Extract text from PDF file"""
    from PyPDF2 import PdfReader
    reader = PdfReader(filepath)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
        text += "\n"
    return text

def extract_text_from_docx(filepath):
    """Extract text from DOCX file"""
    from docx import Document
    doc = Document(filepath)
    return "\n".join([para.text for para in doc.paragraphs])

def extract_text_from_txt(filepath):
    """Extract text from TXT file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def extract_text(filepath):
    """Extract text based on file extension"""
    ext = Path(filepath).suffix.lower()
    if ext == '.pdf':
        return extract_text_from_pdf(filepath)
    elif ext == '.docx':
        return extract_text_from_docx(filepath)
    elif ext == '.txt':
        return extract_text_from_txt(filepath)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def chunk_text(text, chunk_size=1000, overlap=100):
    """Split text into overlapping chunks"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap
    return chunks

def generate_embedding(text, api_key=None):
    """Generate embedding using OpenAI"""
    openai_api_key = api_key or os.environ.get('OPENAI_API_KEY')
    if not openai_api_key:
        raise ValueError("OpenAI API key required. Set OPENAI_API_KEY env var or pass --openai-key")
    
    client = openai.OpenAI(api_key=openai_api_key)
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text[:8000]
    )
    return response.data[0].embedding

def generate_id(text, filename, chunk_index=0):
    """Generate unique ID for a point"""
    hash_input = f"{filename}:{chunk_index}:{text[:100]}"
    return abs(hash(hash_input)) % (2**63)

def upload_to_qdrant(filepath, collection=None, qdrant_url=None, api_key=None, 
                     openai_key=None, metadata=None, chunk_size=1000):
    """Upload document to Qdrant"""
    
    # Config
    url = qdrant_url or os.environ.get('QDRANT_URL', DEFAULT_QDRANT_URL)
    key = api_key or os.environ.get('QDRANT_API_KEY', DEFAULT_API_KEY)
    coll = collection or os.environ.get('QDRANT_COLLECTION', DEFAULT_COLLECTION)
    
    # Connect
    print(f"🔗 Connecting to Qdrant at {url}...")
    client = QdrantClient(url=url, api_key=key)
    
    # Extract text
    print(f"📄 Extracting text from {filepath}...")
    text = extract_text(filepath)
    print(f"   Extracted {len(text)} characters")
    
    # Chunk text
    print(f"✂️  Chunking into pieces of ~{chunk_size} chars...")
    chunks = chunk_text(text, chunk_size=chunk_size)
    print(f"   Created {len(chunks)} chunks")
    
    # Generate embeddings and upload
    print(f"🚀 Uploading to collection '{coll}'...")
    filename = Path(filepath).name
    
    for i, chunk in enumerate(chunks):
        print(f"   Processing chunk {i+1}/{len(chunks)}...", end="\r")
        
        embedding = generate_embedding(chunk, openai_key)
        
        payload = {
            "text": chunk,
            "source": filename,
            "chunk_index": i,
            "total_chunks": len(chunks)
        }
        if metadata:
            payload.update(metadata)
        
        point_id = generate_id(chunk, filename, i)
        
        client.upsert(
            collection_name=coll,
            points=[
                PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload=payload
                )
            ]
        )
    
    print(f"\n✅ Successfully uploaded {len(chunks)} chunks from '{filename}'!")
    print(f"   Collection: {coll}")
    print(f"   Total text: {len(text)} characters")

def main():
    parser = argparse.ArgumentParser(description='Upload documents to Qdrant')
    parser.add_argument('filepath', help='Path to document (PDF, DOCX, or TXT)')
    parser.add_argument('--collection', '-c', default=DEFAULT_COLLECTION, 
                        help=f'Qdrant collection name (default: {DEFAULT_COLLECTION})')
    parser.add_argument('--qdrant-url', '-u', default=DEFAULT_QDRANT_URL,
                        help=f'Qdrant URL (default: {DEFAULT_QDRANT_URL})')
    parser.add_argument('--api-key', '-k', default=DEFAULT_API_KEY,
                        help='Qdrant API key')
    parser.add_argument('--openai-key', '-o', help='OpenAI API key')
    parser.add_argument('--chunk-size', '-s', type=int, default=1000,
                        help='Chunk size in characters (default: 1000)')
    parser.add_argument('--metadata', '-m', nargs='*', 
                        help='Additional metadata as key=value pairs')
    
    args = parser.parse_args()
    
    # Parse metadata
    metadata = {}
    if args.metadata:
        for item in args.metadata:
            key, value = item.split('=', 1)
            metadata[key] = value
    
    try:
        upload_to_qdrant(
            filepath=args.filepath,
            collection=args.collection,
            qdrant_url=args.qdrant_url,
            api_key=args.api_key,
            openai_key=args.openai_key,
            metadata=metadata,
            chunk_size=args.chunk_size
        )
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
