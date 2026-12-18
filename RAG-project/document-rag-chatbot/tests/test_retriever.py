
from pathlib import Path

from backend.chunking import split_document
from backend.retriever import retrieve_documents


if __name__ == "__main__":
    # Read extracted document
    input_path = Path("data/processed/sample1_extracted.md")
    content = input_path.read_text(encoding="utf-8")

    # Create chunks
    chunks = split_document(
        content=content,
        metadata={"source": "sample1.pdf"},
        chunk_size=1000,
        chunk_overlap=150,
    )

    question = "Who is Mowgli?"

    # Perform hybrid retrieval
    results = retrieve_documents(question, chunks)

    print("\nHYBRID RETRIEVAL SUCCESSFUL")
    print("Question:", question)
    print("Number of relevant chunks:", len(results))

    for index, document in enumerate(results, start=1):
        print("\n------------------------------")
        print("Result:", index)
        print("Metadata:", document.metadata)
        print("Content:")
        print(document.page_content[:500])
