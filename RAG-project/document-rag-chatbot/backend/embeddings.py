import os

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()


def create_embeddings(task_type="RETRIEVAL_DOCUMENT"):
    """
    Create Gemini embeddings using Google Cloud Vertex AI.
    Authentication uses Google Cloud Application Default Credentials.
    """

    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
    model_name = os.getenv(
        "EMBEDDING_MODEL",
        "gemini-embedding-001"
    )

    if not project_id:
        raise ValueError(
            "GOOGLE_CLOUD_PROJECT is missing from .env"
        )

    embeddings = GoogleGenerativeAIEmbeddings(
        model=model_name,
        project=project_id,
        location=location,
        vertexai=True,
        task_type=task_type,
    )

    return embeddings
