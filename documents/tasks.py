from langchain_text_splitters import RecursiveCharacterTextSplitter
from .models import Document
from .chroma_store import add_chunks


def chunk_and_embed(document_id: str):
    try:
        doc = Document.objects.get(id=document_id)

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=64,
            separators=["\n\n", "\n", ". ", " "]
        )
        chunks = splitter.split_text(doc.raw_text)

        # Store in ChromaDB
        add_chunks(
            document_id=str(doc.id),
            document_name=doc.name,
            chunks=chunks
        )

        doc.status = 'ready'
        doc.save()

    except Exception as e:
        doc = Document.objects.get(id=document_id)
        doc.status = 'failed'
        doc.save()
        raise e