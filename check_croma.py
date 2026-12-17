import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from documents.chroma_store import collection

count = collection.count()
print(f"Total chunks in ChromaDB: {count}")

# Show which documents are stored
results = collection.get(include=["metadatas"])
docs = set()
for meta in results['metadatas']:
    docs.add(meta['document_name'])

print(f"\nDocuments stored ({len(docs)}):")
for doc in docs:
    print(f"  - {doc}")