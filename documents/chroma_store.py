import chromadb
from chromadb.config import Settings
from langchain_openai import OpenAIEmbeddings
from django.conf import settings
from pathlib import Path

# ChromaDB stores data in this folder locally
CHROMA_PATH = Path(settings.BASE_DIR) / "chroma_store"

# Initialize ChromaDB client
client = chromadb.PersistentClient(path=str(CHROMA_PATH))

# Get or create a collection (like a table in a regular DB)
collection = client.get_or_create_collection(
    name="documents",
    metadata={"hnsw:space": "cosine"}
)

embedder = OpenAIEmbeddings(
    model="text-embedding-ada-002",
    openai_api_key=settings.OPENAI_API_KEY
)


def add_chunks(document_id: str, document_name: str, chunks: list[str]):
    """Store chunks and their embeddings in ChromaDB"""
    if not chunks:
        return

    # Generate embeddings for all chunks at once
    embeddings = embedder.embed_documents(chunks)

    collection.add(
        ids=[f"{document_id}_{i}" for i in range(len(chunks))],
        embeddings=embeddings,
        documents=chunks,
        metadatas=[{
            "document_id": document_id,
            "document_name": document_name,
            "chunk_index": i
        } for i in range(len(chunks))]
    )


def search_chunks(query: str, top_n: int = 5) -> list[dict]:
    """Search ChromaDB for most relevant chunks"""
    query_embedding = embedder.embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_n,
        include=["documents", "metadatas", "distances"]
    )

    chunks = []
    if results and results['documents']:
        for doc, meta, distance in zip(
            results['documents'][0],
            results['metadatas'][0],
            results['distances'][0]
        ):
            chunks.append({
                'text': doc,
                'document_name': meta['document_name'],
                'chunk_index': meta['chunk_index'],
                'relevance_score': round(1 - distance, 4)
            })

    return chunks


def delete_document_chunks(document_id: str):
    """Delete all chunks for a specific document"""
    results = collection.get(
        where={"document_id": document_id}
    )
    if results['ids']:
        collection.delete(ids=results['ids'])