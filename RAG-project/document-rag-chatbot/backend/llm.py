
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


def create_llm():
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    location = os.getenv("CHAT_LOCATION", "global")

    model_name = os.getenv(
        "CHAT_MODEL",
        "gemini-3.8-flash"
    )

    if not project_id:
        raise ValueError("GOOGLE_CLOUD_PROJECT is missing from .env")

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        project=project_id,
        location=location,
        vertexai=True,
        temperature=float(os.getenv("TEMPERATURE", "0.2")),
        max_output_tokens=int(os.getenv("MAX_TOKENS", "2048")),
    )

    return llm
