from .chroma_store import search_chunks


def search_documents(query: str) -> list:
    """Search documents using ChromaDB"""
    return search_chunks(query, top_n=5)