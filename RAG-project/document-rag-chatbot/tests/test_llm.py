
from backend.llm import create_llm


if __name__ == "__main__":
    try:
        # Create Gemini LLM
        llm = create_llm()

        # Send a test question
        question = "What is Retrieval Augmented Generation (RAG)?"

        response = llm.invoke(question)

        print("\nGEMINI LLM TEST SUCCESSFUL")
        print("\nQuestion:", question)
        print("\nGemini Response:")
        print(response.content)

    except Exception as error:
        print("\nGEMINI LLM TEST FAILED")
        print("Error:", error)
