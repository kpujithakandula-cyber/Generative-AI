
from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    RapidOcrOptions,
)
from docling.document_converter import (
    DocumentConverter,
    PdfFormatOption,
)


def create_document_converter():
    """
    Configure Docling for PDF processing with English OCR.
    """

    pipeline_options = PdfPipelineOptions(
        do_ocr=True,
        do_table_structure=True,
        ocr_options=RapidOcrOptions(
            lang=["en"],
            replace_broken_text_layer=True,
        ),
    )

    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=pipeline_options
            )
        }
    )

    return converter


def process_pdf(pdf_path: str):
    """
    Extract content from normal and scanned PDFs.

    Returns:
        Dictionary containing document content and metadata.
    """

    file_path = Path(pdf_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    converter = create_document_converter()

    result = converter.convert(str(file_path))

    document = result.document

    extracted_text = document.export_to_markdown()

    if not extracted_text.strip():
        raise ValueError(
            "No text could be extracted from the PDF."
        )

    return {
        "content": extracted_text,
        "metadata": {
            "source": file_path.name,
            "file_path": str(file_path),
        },
    }
