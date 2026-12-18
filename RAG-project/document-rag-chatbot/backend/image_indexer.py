import json
from pathlib import Path

from backend.image_understanding import describe_image


def index_pdf_images(image_records):

    indexed_images = []

    for image_record in image_records:

        image_path = image_record["image_path"]

        print(f"\nAnalyzing: {image_path}")

        try:
            description = describe_image(image_path)

            indexed_record = {
                "source": image_record["source"],
                "page_number": image_record["page_number"],
                "image_index": image_record["image_index"],
                "image_path": image_path,
                "description": description,
            }

            indexed_images.append(indexed_record)

            print("Image description generated successfully.")

        except Exception as error:
            print(f"Image processing failed: {error}")

    return indexed_images


def save_image_index(indexed_images, output_path):

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    output_file.write_text(
        json.dumps(indexed_images, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"\nImage index saved to: {output_file}")
