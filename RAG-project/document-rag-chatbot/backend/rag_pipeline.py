
from backend.chunking import split_document
from backend.retriever import retrieve_documents
from backend.llm import create_llm


def generate_answer(question: str, content: str, metadata: dict):
    # Step 1: Split document into chunks
    chunks = split_document(
        content=content,
        metadata=metadata,
        chunk_size=1000,
        chunk_overlap=150,
    )

    # Step 2: Retrieve relevant chunks using Hybrid Search
    relevant_chunks = retrieve_documents(
        question=question,
        chunks=chunks,
        k=3,
    )

    if not relevant_chunks:
        return {
            "answer": "I could not find relevant information in the document.",
            "sources": [],
        }

    # Step 3: Prepare context from retrieved chunks
    context = "\n\n".join(
        document.page_content
        for document in relevant_chunks
    )

    # Step 4: Create prompt
    prompt = f"""
    You are a helpful document question-answering assistant.

    Answer the user's question using ONLY the information
    provided in the context below.

    If the answer is not available in the context,
    clearly say that the information is not available
    in the uploaded document.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """

    # Step 5: Generate answer using Gemini
    llm = create_llm()
    response = llm.invoke(prompt)

    answer = response.content

    if isinstance(answer, list):
        answer = "\n".join(
            block["text"]
            for block in answer
            if isinstance(block, dict) and block.get("type") == "text"
        )

    # Step 6: Return answer and source information
    sources = [
        {
            "source": document.metadata.get("source"),
            "chunk_index": document.metadata.get("chunk_index"),
        }
        for document in relevant_chunks
    ]

    return {
        "answer": answer,
        "sources": sources,
    }
