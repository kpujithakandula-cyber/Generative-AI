
from pathlib import Path

from backend.chunking import split_document


if __name__ == "__main__":

    input_path = Path(
        "data/processed/sample1_extracted.md"
    )

    if not input_path.exists():
        raise FileNotFoundError(
            f"Extracted Markdown file not found: {input_path}"
        )

    content = input_path.read_text(encoding="utf-8")

    metadata = {
        "source": "sample1.pdf"
    }

    chunks = split_document(
        content=content,
        metadata=metadata,
        chunk_size=1000,
        chunk_overlap=150,
    )

    print("\nCHUNKING SUCCESSFUL")

    print("\nTotal chunks:", len(chunks))

    for chunk in chunks[:3]:
        print("\n------------------------------")
        print("Chunk index:", chunk.metadata["chunk_index"])
        print("Metadata:", chunk.metadata)
        print("Content:")
        print(chunk.page_content[:500])
