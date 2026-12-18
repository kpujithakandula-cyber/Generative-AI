from backend.image_processor import extract_embedded_images


if __name__ == "__main__":

    pdf_path = "data/uploads/sample.pdf"

    try:
        images = extract_embedded_images(pdf_path)

        print("\nEMBEDDED IMAGE EXTRACTION SUCCESSFUL")

        print("Total images extracted:", len(images))

        for image in images[:10]:
            print("\nPage number:", image["page_number"])
            print("Image index:", image["image_index"])
            print("Image path:", image["image_path"])

    except Exception as error:
        print("\nIMAGE EXTRACTION FAILED")
        print("Error:", error)
