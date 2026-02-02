---
name: qdrant-uploader
description: Upload documents (PDF, DOCX, TXT) to Qdrant vector database with automatic text extraction, chunking, and embedding generation. Search documents using semantic similarity. Use when John/Pedro Almeida or other users need to upload documents to the 'familia_costa' collection in Qdrant, or when searching for information in uploaded documents.
---

# Qdrant Uploader Skill

Upload documents and search semantic information in Qdrant vector database.

## Default Configuration

| Setting | Value |
|---------|-------|
| Qdrant URL | `https://qdrant.robsonway.com` |
| API Key | `Good4540AL` |
| Collection | `familia_costa` |
| Embedding Model | `text-embedding-3-small` |

## Quick Start

### Upload a Document

```bash
python scripts/upload_document.py documento.pdf
```

With custom metadata:
```bash
python scripts/upload_document.py historia.docx --metadata categoria=familia data=2024-01-15 autor=joao
```

### Search Documents

```bash
python scripts/search_documents.py "informações sobre a propriedade em Lisboa"
```

## Prerequisites

```bash
pip install qdrant-client openai PyPDF2 python-docx
```

Set OpenAI API key:
```bash
export OPENAI_API_KEY="sk-..."
```

## Available Scripts

### upload_document.py
Upload documents to Qdrant with automatic chunking.

**Usage:**
```bash
python scripts/upload_document.py <filepath> [options]
```

**Options:**
- `--collection, -c`: Collection name (default: familia_costa)
- `--chunk-size, -s`: Characters per chunk (default: 1000)
- `--metadata, -m`: Key=value pairs for metadata

**Examples:**
```bash
# Simple upload
python scripts/upload_document.py contrato.pdf

# With metadata
python scripts/upload_document.py certidao.pdf --metadata tipo=certidao local=porto

# Different collection
python scripts/upload_document.py doc.txt --collection outros_documentos
```

### search_documents.py
Search uploaded documents using semantic similarity.

**Usage:**
```bash
python scripts/search_documents.py "query de pesquisa" [options]
```

**Options:**
- `--limit, -l`: Number of results (default: 5)
- `--collection, -c`: Collection name

**Examples:**
```bash
python scripts/search_documents.py "propriedade em lisboa"
python scripts/search_documents.py "testamento do avô" --limit 10
```

## Workflow

1. **Extract**: Script reads PDF/DOCX/TXT
2. **Chunk**: Text split into overlapping chunks (~1000 chars)
3. **Embed**: OpenAI generates 1536-dimensional vectors
4. **Store**: Chunks uploaded to Qdrant with metadata
5. **Search**: Query converted to embedding, find similar chunks

## Supported File Types

| Type | Extension | Parser |
|------|-----------|--------|
| PDF | `.pdf` | PyPDF2 |
| Word | `.docx` | python-docx |
| Text | `.txt` | Built-in |

## Document Structure

Each chunk stored in Qdrant contains:
```json
{
  "text": "chunk content...",
  "source": "filename.pdf",
  "chunk_index": 0,
  "total_chunks": 5
}
```

Plus any custom metadata provided via `--metadata`.

## Tips

- **Chunk size**: Smaller chunks (500) = more precise, Larger (2000) = more context
- **Metadata**: Always include source, date, category for filtering
- **File naming**: Use descriptive names, they become the `source` field
- **Search**: Use natural language questions for best results

## Troubleshooting

**"Missing dependency"**
→ Run: `pip install qdrant-client openai PyPDF2 python-docx`

**"OpenAI API key required"**
→ Set environment variable: `export OPENAI_API_KEY="sk-..."`

**"Connection refused"**
→ Check Qdrant URL and API key configuration

**"Unsupported file type"**
→ Convert to PDF, DOCX, or TXT first

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `QDRANT_URL` | Qdrant server URL | https://qdrant.robsonway.com |
| `QDRANT_API_KEY` | Authentication key | Good4540AL |
| `QDRANT_COLLECTION` | Default collection | familia_costa |
| `OPENAI_API_KEY` | Required for embeddings | None |
