from backend.image_processor import extract_pdf_pages_as_images


if __name__ == "__main__":

    pdf_path = "data/uploads/sample.pdf"

    try:
        page_images = extract_pdf_pages_as_images(pdf_path)

        print("\nPDF PAGE IMAGE EXTRACTION SUCCESSFUL")

        print("Total pages converted:", len(page_images))

        for page in page_images[:5]:
            print("\nPage number:", page["page_number"])
            print("Image path:", page["image_path"])

    except Exception as error:
        print("\nIMAGE EXTRACTION FAILED")
        print("Error:", error)
