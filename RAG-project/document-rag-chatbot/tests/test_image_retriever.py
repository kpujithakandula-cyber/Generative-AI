import json
from pathlib import Path

from backend.image_retriever import (
    create_image_vector_store,
    retrieve_images,
)


if __name__ == "__main__":

    try:
        # Step 1: Load image descriptions
        index_path = Path(
            "data/processed/sample_image_index.json"
        )

        indexed_images = json.loads(
            index_path.read_text(encoding="utf-8")
        )

        print("Total indexed images:", len(indexed_images))

        # Step 2: Store image descriptions in ChromaDB
        create_image_vector_store(indexed_images)

        print("\nIMAGE VECTOR STORAGE SUCCESSFUL")

        # Step 3: Ask an image-related question
        question = "Find the image about Artificial Intelligence"

        print("\nSearch question:", question)

        # Step 4: Retrieve matching images
        results = retrieve_images(question, k=3)

        print("\nIMAGE RETRIEVAL SUCCESSFUL")
        print("Number of images retrieved:", len(results))

        # Step 5: Display results
        for index, document in enumerate(results, start=1):

            print("\n------------------------------")
            print("Result:", index)
            print("Source:", document.metadata["source"])
            print("Page number:", document.metadata["page_number"])
            print("Image index:", document.metadata["image_index"])
            print("Image path:", document.metadata["image_path"])
            print("\nDescription:")
            print(document.page_content[:500])

    except Exception as error:
        print("\nIMAGE RETRIEVAL FAILED")
        print("Error:", error)
