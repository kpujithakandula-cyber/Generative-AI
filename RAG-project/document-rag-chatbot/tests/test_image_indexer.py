from pathlib import Path

from backend.image_processor import extract_embedded_images
from backend.image_indexer import index_pdf_images, save_image_index


if __name__ == "__main__":

    pdf_path = "data/uploads/sample.pdf"

    try:
        # Step 1: Extract embedded images
        image_records = extract_embedded_images(pdf_path)

        print("Total extracted images:", len(image_records))

        # Step 2: Generate descriptions using Gemini Vision
        indexed_images = index_pdf_images(image_records)

        # Step 3: Save descriptions and metadata
        save_image_index(
            indexed_images,
            "data/processed/sample_image_index.json",
        )

        print("\nIMAGE INDEXING COMPLETED")
        print("Successfully indexed:", len(indexed_images))

    except Exception as error:
        print("\nIMAGE INDEXING FAILED")
        print("Error:", error)
