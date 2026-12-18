import os
import base64
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

load_dotenv()


def create_vision_model():
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
    location = os.getenv("CHAT_LOCATION", "global")

    model_name = os.getenv(
        "VISION_MODEL",
        os.getenv("CHAT_MODEL", "gemini-3.8-flash")
    )

    if not project_id:
        raise ValueError("GOOGLE_CLOUD_PROJECT is missing from .env")

    return ChatGoogleGenerativeAI(
        model=model_name,
        project=project_id,
        location=location,
        vertexai=True,
        max_output_tokens=1024,
    )


def describe_image(image_path: str):
    image_file = Path(image_path)

    if not image_file.exists():
        raise FileNotFoundError(f"Image not found: {image_file}")

    # Read image bytes
    image_bytes = image_file.read_bytes()

    # Convert binary image data into Base64 string
    base64_image = base64.b64encode(image_bytes).decode("utf-8")

    extension = image_file.suffix.lower()

    mime_types = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }

    mime_type = mime_types.get(extension)

    if not mime_type:
        raise ValueError(f"Unsupported image format: {extension}")

    vision_model = create_vision_model()

    message = HumanMessage(
        content=[
            {
                "type": "text",
                "text": """
                Analyze this image extracted from a PDF.

                Describe:
                1. What is visible in the image?
                2. Does it contain a diagram, chart, photograph,
                   illustration, or scanned text?
                3. What is the main subject?
                4. Explain important labels, objects, and relationships.
                5. What questions could a user ask about this image?

                Provide a clear and searchable description.
                Do not invent details that are not visible.
                """
            },
            {
                "type": "image",
                "base64": base64_image,
                "mime_type": mime_type,
            }
        ]
    )

    response = vision_model.invoke([message])

    description = response.content

    if isinstance(description, list):
        description = "\n".join(
            block["text"]
            for block in description
            if isinstance(block, dict) and block.get("type") == "text"
        )

    return description
