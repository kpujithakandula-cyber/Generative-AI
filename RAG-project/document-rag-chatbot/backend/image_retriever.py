import os

from langchain_chroma import Chroma
from langchain_core.documents import Document

from backend.embeddings import create_embeddings


def create_image_vector_store(indexed_images):

    if not indexed_images:
        raise ValueError("No indexed images provided.")

    persist_directory = os.getenv(
        "CHROMA_DB_PATH",
        "./data/chroma_db"
    )

    embeddings = create_embeddings(
        task_type="RETRIEVAL_DOCUMENT"
    )

    image_documents = []

    for image in indexed_images:

        document = Document(
            page_content=image["description"],
            metadata={
                "source": image["source"],
                "page_number": image["page_number"],
                "image_index": image["image_index"],
                "image_path": image["image_path"],
                "content_type": "image",
            }
        )

        image_documents.append(document)

    vector_store = Chroma(
        collection_name="document_image_collection",
        embedding_function=embeddings,
        persist_directory=persist_directory,
    )

    ids = [
        f"{image['source']}:{image['page_number']}:{image['image_index']}"
        for image in indexed_images
    ]

    vector_store.add_documents(
        documents=image_documents,
        ids=ids
    )

    return vector_store


def retrieve_images(question: str, k: int = 3):

    persist_directory = os.getenv(
        "CHROMA_DB_PATH",
        "./data/chroma_db"
    )

    embeddings = create_embeddings(
        task_type="RETRIEVAL_QUERY"
    )

    vector_store = Chroma(
        collection_name="document_image_collection",
        embedding_function=embeddings,
        persist_directory=persist_directory,
    )

    results = vector_store.similarity_search(
        query=question,
        k=k,
    )

    return results
