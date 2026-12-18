
import os

from langchain_chroma import Chroma
from langchain_community.retrievers import BM25Retriever

from backend.embeddings import create_embeddings


def create_hybrid_retriever(chunks):
    if not chunks:
        raise ValueError("No document chunks provided.")

    # 1. Create BM25 keyword retriever
    bm25_retriever = BM25Retriever.from_documents(chunks)
    bm25_retriever.k = 5

    # 2. Connect to existing ChromaDB
    persist_directory = os.getenv(
        "CHROMA_DB_PATH",
        "./data/chroma_db"
    )

    embeddings = create_embeddings(
        task_type="RETRIEVAL_QUERY"
    )

    vector_store = Chroma(
        collection_name="document_rag_collection",
        embedding_function=embeddings,
        persist_directory=persist_directory,
    )

    # 3. Create vector retriever
    vector_retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 5}
    )

    return bm25_retriever, vector_retriever


def retrieve_documents(question: str, chunks, k: int = 3):
    bm25_retriever, vector_retriever = create_hybrid_retriever(chunks)

    # 4. Retrieve results from both methods
    bm25_results = bm25_retriever.invoke(question)
    vector_results = vector_retriever.invoke(question)

    # 5. Combine results using Reciprocal Rank Fusion (RRF)
    scores = {}
    documents = {}

    for results in [bm25_results, vector_results]:
        for rank, document in enumerate(results, start=1):
            key = (
                document.metadata.get("source", ""),
                document.metadata.get("chunk_index", ""),
            )

            scores[key] = scores.get(key, 0) + 1 / (60 + rank)
            documents[key] = document

    # 6. Rank combined results
    ranked_keys = sorted(
        scores,
        key=lambda key: scores[key],
        reverse=True
    )

    return [documents[key] for key in ranked_keys[:k]]
