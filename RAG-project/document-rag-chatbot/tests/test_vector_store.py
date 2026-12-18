
from pathlib import Path

from backend.chunking import split_document
from backend.vector_store import create_vector_store


if __name__ == "__main__":
    # Step 1: Read the extracted Markdown file
    input_path = Path("data/processed/sample1_extracted.md")
    content = input_path.read_text(encoding="utf-8")

    # Step 2: Split the document into chunks
    metadata = {"source": "sample1.pdf"}

    chunks = split_document(
        content=content,
        metadata=metadata,
        chunk_size=1000,
        chunk_overlap=150,
    )

    print("Total chunks created:", len(chunks))

    # Step 3: Store chunks and embeddings in ChromaDB
    vector_store = create_vector_store(chunks)

    # Step 4: Verify stored records
    stored_data = vector_store.get()
    stored_ids = stored_data["ids"]

    print("\nCHROMADB STORAGE SUCCESSFUL")
    print("Total records stored:", len(stored_ids))
    print("Database location: data/chroma_db")

    if stored_ids:
        print("\nFirst stored record ID:", stored_ids[0])
