from pathlib import Path
import pymupdf  # PyMuPDF


def extract_pdf_pages_as_images(
    pdf_path: str,
    output_dir: str = "data/page_images",
    dpi: int = 150,
):
    pdf_file = Path(pdf_path)

    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_file}")

    if pdf_file.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    # Create a separate folder for each PDF
    document_output_dir = Path(output_dir) / pdf_file.stem
    document_output_dir.mkdir(parents=True, exist_ok=True)

    page_images = []

    # Open PDF
    pdf_document = pymupdf.open(pdf_file)

    try:
        for page_index, page in enumerate(pdf_document):

            # Convert page number to human-readable numbering
            page_number = page_index + 1

            # Render PDF page as an image
            pixmap = page.get_pixmap(
                dpi=dpi,
                alpha=False
            )

            # Save page image
            image_path = document_output_dir / (
                f"page_{page_number:03d}.png"
            )

            pixmap.save(str(image_path))

            page_images.append({
                "source": pdf_file.name,
                "page_number": page_number,
                "image_path": str(image_path),
            })

    finally:
        pdf_document.close()

    return page_images



def extract_embedded_images(
    pdf_path: str,
    output_dir: str = "data/extracted_images",
):
    pdf_file = Path(pdf_path)

    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_file}")

    output_path = Path(output_dir) / pdf_file.stem
    output_path.mkdir(parents=True, exist_ok=True)

    extracted_images = []

    pdf_document = pymupdf.open(pdf_file)

    try:
        for page_index, page in enumerate(pdf_document):

            page_number = page_index + 1

            image_list = page.get_images(full=True)

            for image_index, image_info in enumerate(image_list, start=1):

                xref = image_info[0]

                image_data = pdf_document.extract_image(xref)

                image_bytes = image_data["image"]
                image_extension = image_data["ext"]

                image_name = (
                    f"page_{page_number:03d}_image_{image_index:03d}."
                    f"{image_extension}"
                )

                image_path = output_path / image_name

                image_path.write_bytes(image_bytes)

                extracted_images.append({
                    "source": pdf_file.name,
                    "page_number": page_number,
                    "image_index": image_index,
                    "image_path": str(image_path),
                })

    finally:
        pdf_document.close()

    return extracted_images

