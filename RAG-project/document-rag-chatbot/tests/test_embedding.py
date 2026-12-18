
from backend.chunking import split_document
from backend.embeddings import create_embeddings

from pathlib import Path


if __name__ == "__main__":

    # Read extracted document
    input_path = Path(
        "data/processed/sample1_extracted.md"
    )

    content = input_path.read_text(encoding="utf-8")

    # Create chunks
    chunks = split_document(
        content=content,
        metadata={"source": "sample1.pdf"},
        chunk_size=1000,
        chunk_overlap=150,
    )

    print("Total chunks:", len(chunks))

    # Create embedding model
    embeddings = create_embeddings(
        task_type="RETRIEVAL_DOCUMENT"
    )

    # Test only first 3 chunks
    sample_chunks = chunks[:3]

    vectors = embeddings.embed_documents(
        [chunk.page_content for chunk in sample_chunks]
    )

    print("\nEMBEDDING GENERATION SUCCESSFUL")

    print("Number of embeddings:", len(vectors))

    print("Dimensions:", len(vectors[0]))

    print("\nFirst embedding preview:")
    print(vectors[0][:10])
