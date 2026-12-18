
from pathlib import Path

from backend.document_processor import process_pdf


if __name__ == "__main__":

    pdf_path = "data/uploads/sample1.pdf"

    try:
        result = process_pdf(pdf_path)

        print("\nPDF PROCESSING SUCCESSFUL")

        print("\nDocument:")
        print(result["metadata"]["source"])

        print("\nTotal extracted characters:")
        print(len(result["content"]))

        # Save the complete extracted content
        output_path = Path(
            "data/processed/sample1_extracted.md"
        )

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path.write_text(
            result["content"],
            encoding="utf-8"
        )

        print("\nComplete extracted content saved successfully!")
        print("Output file:", output_path)

        # Display only a preview in terminal
        print("\nExtracted Content Preview:")
        print(result["content"][:1000])

    except Exception as error:
        print("PDF processing failed:", error)
