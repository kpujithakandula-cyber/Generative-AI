from backend.image_understanding import describe_image

if __name__ == "__main__":

    image_path = (
        "data/extracted_images/sample/"
        "page_001_image_001.png"
    )

    try:
        print("\nAnalyzing image using Gemini Vision...")

        description = describe_image(image_path)

        print("\nGEMINI VISION SUCCESSFUL")

        print("\nImage description:")
        print(description)

    except Exception as error:
        print("\nGEMINI VISION FAILED")
        print("Error:", error)
