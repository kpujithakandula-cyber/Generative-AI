from backend.page_retriever import retrieve_page_image


if __name__ == "__main__":
    try:
        pdf_path = "data/uploads/sample.pdf"
        page_number = 2

        print("Requested page:", page_number)

        image_path = retrieve_page_image(
            pdf_path=pdf_path,
            page_number=page_number,
        )

        print("\nPAGE RETRIEVAL SUCCESSFUL")
        print("Image path:", image_path)

    except Exception as error:
        print("\nPAGE RETRIEVAL FAILED")
        print("Error:", error)