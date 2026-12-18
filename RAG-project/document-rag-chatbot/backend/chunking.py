
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

from langchain_core.documents import Document


def split_document(
    content: str,
    metadata: dict,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
):
    """
    Split extracted Markdown content into smaller chunks.

    First split using Markdown headings.
    Then split large sections using character-based splitting.
    """

    if not content or not content.strip():
        raise ValueError("Document content is empty.")

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size."
        )

    # Step 1: Split based on Markdown headings
    headers_to_split_on = [
        ("#", "Header 1"),
        ("##", "Header 2"),
        ("###", "Header 3"),
    ]

    markdown_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False,
    )

    markdown_documents = markdown_splitter.split_text(content)

    # Step 2: Split large sections into smaller chunks
    recursive_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    chunks = recursive_splitter.split_documents(
        markdown_documents
    )

    # Step 3: Attach original document metadata
    for index, chunk in enumerate(chunks):
        chunk.metadata.update(metadata)
        chunk.metadata["chunk_index"] = index

    return chunks
