import sys
import re
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from backend.document_processor import process_pdf
from backend.chunking import split_document
from backend.vector_store import create_vector_store
from backend.rag_pipeline import generate_answer

from backend.image_processor import (
    extract_pdf_pages_as_images,
    extract_embedded_images,
)

from backend.image_indexer import (
    index_pdf_images,
    save_image_index,
)

from backend.image_retriever import (
    create_image_vector_store,
    retrieve_images,
)

from backend.page_retriever import retrieve_page_image


# --------------------------------
# STREAMLIT CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Document RAG Chatbot",
    page_icon="📚",
    layout="wide"
)


# --------------------------------
# SESSION STATE
# --------------------------------

defaults = {
    "document_content": None,
    "document_metadata": None,
    "chat_history": [],
    "document_processed": False,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------
# HELPER: GET IMAGES FROM A PAGE
# --------------------------------

def get_page_embedded_images(pdf_path, page_number):

    pdf_file = Path(pdf_path)

    index_path = (
        Path("data/processed")
        / f"{pdf_file.stem}_image_index.json"
    )

    if not index_path.exists():
        return []

    indexed_images = json.loads(
        index_path.read_text(encoding="utf-8")
    )

    page_images = [
        image for image in indexed_images
        if image["source"] == pdf_file.name
        and int(image["page_number"]) == page_number
    ]

    return page_images


# --------------------------------
# DOCUMENT PROCESSING
# --------------------------------

def process_uploaded_document(uploaded_file):

    upload_dir = Path("data/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)

    pdf_path = upload_dir / uploaded_file.name

    pdf_path.write_bytes(uploaded_file.getvalue())

    with st.spinner("Processing document and extracting images..."):

        # 1. Extract text using Docling OCR
        result = process_pdf(str(pdf_path))

        content = result["content"]
        metadata = result["metadata"]

        # 2. Split extracted text into chunks
        chunks = split_document(
            content=content,
            metadata=metadata,
            chunk_size=1000,
            chunk_overlap=150,
        )

        # 3. Store text embeddings
        create_vector_store(chunks)

        # 4. Render full PDF pages
        extract_pdf_pages_as_images(
            pdf_path=str(pdf_path)
        )

        # 5. Extract embedded PDF images
        extracted_images = extract_embedded_images(
            pdf_path=str(pdf_path)
        )

        # 6. Generate image descriptions using Gemini Vision
        indexed_images = index_pdf_images(extracted_images)

        # 7. Store image descriptions in ChromaDB
        index_path = (
            Path("data/processed")
            / f"{pdf_path.stem}_image_index.json"
        )

        if indexed_images:

            create_image_vector_store(indexed_images)

            save_image_index(
                indexed_images,
                index_path
            )

        else:

            # Avoid using an old index for a newly processed PDF
            if index_path.exists():
                index_path.unlink()

        # Save document details in session state
        st.session_state.document_content = content
        st.session_state.document_metadata = metadata
        st.session_state.chat_history = []
        st.session_state.document_processed = True


# --------------------------------
# INITIAL PAGE: DOCUMENT UPLOAD
# --------------------------------

if not st.session_state.document_content:

    st.markdown(
        """
        <div style="text-align:center; padding-top:100px;">
            <h1>📚 Document RAG Chatbot</h1>
            <h3>What would you like to learn from your documents?</h3>
            <p style="color:gray;">
                Upload a PDF and start asking questions.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.markdown("### 📄 Upload your document")

        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            label_visibility="collapsed"
        )

        if uploaded_file is not None:

            st.success(f"Selected: {uploaded_file.name}")

            if st.button(
                "Process Document",
                use_container_width=True
            ):

                try:

                    process_uploaded_document(uploaded_file)

                    st.success(
                        "Document, pages, and images processed successfully!"
                    )

                    st.rerun()

                except Exception as error:

                    st.error(f"Processing failed: {error}")


# --------------------------------
# CHAT PAGE
# --------------------------------

else:

    st.title("📚 Document RAG Chatbot")

    st.caption(
        f"Currently chatting with: "
        f"{st.session_state.document_metadata['source']}"
    )

    if st.button("Upload another document"):

        st.session_state.document_content = None
        st.session_state.document_metadata = None
        st.session_state.chat_history = []
        st.session_state.document_processed = False

        st.rerun()

    st.divider()

    # --------------------------------
    # DISPLAY CHAT HISTORY
    # --------------------------------

    for chat in st.session_state.chat_history:

        with st.chat_message("user"):
            st.write(chat["question"])

        with st.chat_message("assistant"):

            st.write(chat["answer"])

            for image_path in chat.get("images", []):

                if Path(image_path).exists():
                    st.image(
                        image_path,
                        use_container_width=True
                    )

            with st.expander("View Sources"):

                for source in chat.get("sources", []):
                    st.write(source)

    # --------------------------------
    # CHAT INPUT
    # --------------------------------

    question = st.chat_input(
        "Ask anything or request a PDF page or image..."
    )

    if question:

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):

            try:

                pdf_path = st.session_state.document_metadata[
                    "file_path"
                ]

                # --------------------------------
                # 1. IMAGE REQUEST FROM A SPECIFIC PAGE
                # --------------------------------

                page_image_match = re.search(
                    r"\b(?:image|picture|figure|diagram|illustration)"
                    r"\b.*?\bpage(?:\s+number)?\s+(\d+)\b"
                    r"|\bpage(?:\s+number)?\s+(\d+)\b"
                    r".*?\b(?:image|picture|figure|diagram|illustration)\b",
                    question,
                    re.IGNORECASE
                )

                if page_image_match:

                    page_number = int(
                        page_image_match.group(1)
                        or page_image_match.group(2)
                    )

                    with st.spinner(
                        f"Finding images on page {page_number}..."
                    ):

                        page_images = get_page_embedded_images(
                            pdf_path,
                            page_number
                        )

                    images = []
                    sources = []

                    if page_images:

                        answer = (
                            f"Found {len(page_images)} extracted image(s) "
                            f"on page {page_number}."
                        )

                        st.success(answer)

                        for index, image in enumerate(
                            page_images,
                            start=1
                        ):

                            image_path = image["image_path"]

                            if not Path(image_path).exists():
                                continue

                            st.markdown(
                                f"#### Image {index} — Page {page_number}"
                            )

                            st.image(
                                image_path,
                                use_container_width=True
                            )

                            with st.expander("Image description"):
                                st.write(image["description"])

                            images.append(image_path)

                            sources.append({
                                "source": image["source"],
                                "page_number": page_number,
                                "image_index": image["image_index"],
                            })

                        if not images:
                            answer = (
                                f"Image files were indexed for page "
                                f"{page_number}, but their files could "
                                "not be found."
                            )

                            st.warning(answer)

                    else:

                        answer = (
                            f"No embedded images were found on page "
                            f"{page_number}."
                        )

                        st.info(answer)

                    st.session_state.chat_history.append({
                        "question": question,
                        "answer": answer,
                        "sources": sources,
                        "images": images,
                    })


                # --------------------------------
                # 2. FULL PDF PAGE RETRIEVAL
                # --------------------------------

                else:

                    page_match = re.search(
                        r"\bpage(?:\s+number)?\s+(\d+)\b",
                        question,
                        re.IGNORECASE
                    )

                    if page_match:

                        page_number = int(page_match.group(1))

                        with st.spinner(
                            f"Retrieving page {page_number}..."
                        ):

                            image_path = retrieve_page_image(
                                pdf_path=pdf_path,
                                page_number=page_number,
                            )

                        answer = (
                            f"Here is page {page_number} of your PDF."
                        )

                        st.success(
                            f"Retrieved page {page_number}"
                        )

                        st.image(
                            image_path,
                            caption=f"Page {page_number}",
                            use_container_width=True
                        )

                        st.session_state.chat_history.append({
                            "question": question,
                            "answer": answer,
                            "sources": [{
                                "page_number": page_number,
                                "image_path": image_path,
                            }],
                            "images": [image_path],
                        })


                    # --------------------------------
                    # 3. GENERAL SEMANTIC IMAGE SEARCH
                    # --------------------------------

                    elif any(
                        word in question.lower()
                        for word in [
                            "image",
                            "picture",
                            "figure",
                            "diagram",
                            "illustration",
                            "visual",
                        ]
                    ):

                        with st.spinner(
                            "Searching for relevant images..."
                        ):

                            results = retrieve_images(
                                question=question,
                                k=20
                            )

                        # Restrict results to the active PDF
                        active_source = st.session_state.document_metadata[
                            "source"
                        ]

                        results = [
                            document for document in results
                            if document.metadata.get("source") == active_source
                        ][:3]

                        images = []
                        sources = []

                        if results:

                            answer = (
                                f"I found {len(results)} relevant images "
                                "in your PDF."
                            )

                            st.write(answer)

                            for index, document in enumerate(
                                results,
                                start=1
                            ):

                                image_path = document.metadata["image_path"]

                                if not Path(image_path).exists():
                                    continue

                                st.markdown(
                                    f"#### Image {index} — Page "
                                    f"{document.metadata['page_number']}"
                                )

                                st.image(
                                    image_path,
                                    use_container_width=True
                                )

                                with st.expander("Image description"):
                                    st.write(document.page_content)

                                images.append(image_path)

                                sources.append({
                                    "source": document.metadata["source"],
                                    "page_number": document.metadata["page_number"],
                                    "image_index": document.metadata["image_index"],
                                })

                            if not images:
                                answer = "No available image files were found."
                                st.warning(answer)

                        else:

                            answer = "No relevant images were found."
                            st.warning(answer)

                        st.session_state.chat_history.append({
                            "question": question,
                            "answer": answer,
                            "sources": sources,
                            "images": images,
                        })


                    # --------------------------------
                    # 4. NORMAL DOCUMENT QUESTION ANSWERING
                    # --------------------------------

                    else:

                        with st.spinner("Finding your answer..."):

                            result = generate_answer(
                                question=question,
                                content=st.session_state.document_content,
                                metadata=st.session_state.document_metadata,
                            )

                        answer = result["answer"]
                        sources = result["sources"]

                        st.write(answer)

                        images = []

                        # Also search for related images
                        try:

                            with st.spinner(
                                "Searching for related images..."
                            ):

                                image_results = retrieve_images(
                                    question=question,
                                    k=20
                                )

                            active_source = (
                                st.session_state.document_metadata["source"]
                            )

                            image_results = [
                                document for document in image_results
                                if document.metadata.get("source") == active_source
                            ][:3]

                            if image_results:

                                st.markdown(
                                    "### 🖼️ Related images from your document"
                                )

                                for index, document in enumerate(
                                    image_results,
                                    start=1
                                ):

                                    image_path = document.metadata["image_path"]

                                    if not Path(image_path).exists():
                                        continue

                                    st.markdown(
                                        f"**Image {index} — Page "
                                        f"{document.metadata['page_number']}**"
                                    )

                                    st.image(
                                        image_path,
                                        use_container_width=True
                                    )

                                    images.append(image_path)

                            else:

                                st.info(
                                    "No related images were found."
                                )

                        except Exception as image_error:

                            st.warning(
                                f"Image search could not be completed: "
                                f"{image_error}"
                            )

                        with st.expander("View Sources"):

                            for source in sources:
                                st.write(source)

                        st.session_state.chat_history.append({
                            "question": question,
                            "answer": answer,
                            "sources": sources,
                            "images": images,
                        })

            except Exception as error:

                st.error(
                    f"Unable to process your request: {error}"
                )
