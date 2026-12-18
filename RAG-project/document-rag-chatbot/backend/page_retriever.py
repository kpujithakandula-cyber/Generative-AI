from pathlib import Path


def retrieve_page_image(
    pdf_path: str,
    page_number: int,
    page_images_dir: str = "data/page_images",
):
    pdf_file = Path(pdf_path)

    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_file}")

    if page_number < 1:
        raise ValueError("Page number must be 1 or greater.")

    image_path = (
        Path(page_images_dir)
        / pdf_file.stem
        / f"page_{page_number:03d}.png"
    )

    if not image_path.exists():
        raise FileNotFoundError(
            f"Page {page_number} image not found: {image_path}"
        )

    return str(image_path)