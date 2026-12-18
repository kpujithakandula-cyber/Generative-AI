import os
from langchain_chroma import Chroma
from backend.embeddings import create_embeddings


def create_vector_store(chunks):
    if not chunks:
        raise ValueError("No document chunks provided.")

    persist_directory = os.getenv(
        "CHROMA_DB_PATH",
        "./data/chroma_db"
    )

    embeddings = create_embeddings(
        task_type="RETRIEVAL_DOCUMENT"
    )

    vector_store = Chroma(
        collection_name="document_rag_collection",
        embedding_function=embeddings,
        persist_directory=persist_directory,
    )

    ids = [
        f"{chunk.metadata.get('source', 'document')}:{chunk.metadata['chunk_index']}"
        for chunk in chunks
    ]

    vector_store.add_documents(
        documents=chunks,
        ids=ids
    )

    return vector_store