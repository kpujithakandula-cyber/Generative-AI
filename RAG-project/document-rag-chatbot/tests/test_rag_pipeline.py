
from pathlib import Path

from backend.rag_pipeline import generate_answer


if __name__ == "__main__":
    try:
        # Step 1: Load extracted document content
        input_path = Path("data/processed/sample1_extracted.md")

        content = input_path.read_text(encoding="utf-8")

        metadata = {
            "source": "sample1.pdf"
        }

        # Step 2: Ask a question
        question = "Who is Mowgli and who raised him?"

        print("\nQUESTION:", question)
        print("\nProcessing your question...")

        # Step 3: Execute complete RAG pipeline
        result = generate_answer(
            question=question,
            content=content,
            metadata=metadata,
        )

        # Step 4: Display generated answer
        print("\n========== RAG PIPELINE SUCCESSFUL ==========")

        print("\nGENERATED ANSWER:")
        print(result["answer"])

        print("\nSOURCE DOCUMENTS:")
        for source in result["sources"]:
            print(source)

    except Exception as error:
        print("\nRAG PIPELINE FAILED")
        print("Error:", error)
