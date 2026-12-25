
import streamlit as st
import tempfile
import hashlib
import time
from pathlib import Path

from auth.auth_ui import authentication_page

from graph.workflow import rag_graph
from graph.nodes import vector_store

from history.database import (
    create_tables,
    create_conversation,
    save_message,
    get_conversations,
    get_messages,
    delete_conversation
)

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="SmartDocs AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize chat history database
create_tables()


# ==================================================
# 2. SESSION STATE
# ==================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "navigation_page" not in st.session_state:
    st.session_state.navigation_page = "Dashboard"

if "active_conversation_id" not in st.session_state:
    st.session_state.active_conversation_id = None

if "active_selected_document" not in st.session_state:
    st.session_state.active_selected_document = None


# ==================================================
# 3. AUTHENTICATION
# ==================================================

if not st.session_state.authenticated:

    authentication_page()

    st.stop()


# Current logged-in user
user_id = st.session_state.user["id"]


# ==================================================
# 4. NAVIGATION AND CHAT CALLBACKS
# ==================================================

def navigate_to_upload():
    st.session_state.navigation_page = "Upload PDF"


def navigate_to_chat():
    st.session_state.navigation_page = "AI Chat"


def start_new_chat():

    st.session_state.active_conversation_id = None
    st.session_state.messages = []
    st.session_state.active_selected_document = None
    st.session_state.navigation_page = "AI Chat"


def open_conversation(conversation_id):

    conversations = get_conversations(user_id)

    for conversation in conversations:

        if conversation[0] == conversation_id:

            st.session_state.active_conversation_id = conversation_id

            st.session_state.messages = get_messages(
                conversation_id
            )

            st.session_state.active_selected_document = conversation[2]

            st.session_state.navigation_page = "AI Chat"

            break


def remove_conversation(conversation_id):

    delete_conversation(
        conversation_id,
        user_id
    )

    if st.session_state.active_conversation_id == conversation_id:

        st.session_state.active_conversation_id = None
        st.session_state.messages = []
        st.session_state.active_selected_document = None

    st.rerun()


def logout():

    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.messages = []

    st.session_state.active_conversation_id = None
    st.session_state.active_selected_document = None

    st.session_state.navigation_page = "Dashboard"


# ==================================================
# 5. GET CURRENT USER DOCUMENTS
# ==================================================

def get_documents():

    data = vector_store.get(
        where={"user_id": user_id},
        include=["metadatas"]
    )

    documents = {}

    for vector_id, metadata in zip(
        data["ids"],
        data["metadatas"]
    ):

        if not metadata:
            continue

        file_id = metadata.get("file_id")

        filename = metadata.get(
            "source",
            "Unknown PDF"
        )

        if file_id:
            key = file_id
        else:
            key = f"legacy_{filename}"

        if key not in documents:

            documents[key] = {
                "filename": Path(filename).name,
                "source": filename,
                "file_id": file_id,
                "legacy_ids": [],
                "chunks": 0,
                "pages": set()
            }

        documents[key]["chunks"] += 1

        if not file_id:
            documents[key]["legacy_ids"].append(vector_id)

        page_number = metadata.get("page")

        if page_number is not None:
            documents[key]["pages"].add(page_number + 1)

    return documents


# ==================================================
# 6. DOCUMENT SELECTOR
# ==================================================

def get_document_options():

    documents = get_documents()

    options = {
        "All documents": "All documents"
    }

    for key, document in documents.items():

        label = document["filename"]

        if label in options:
            label = f"{label} ({key[:8]})"

        options[label] = document["source"]

    return options


# ==================================================
# 7. PROCESS PDF FUNCTION
# ==================================================

def process_pdf(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(file_bytes).hexdigest()

    # Check duplicate only for current user
    existing = vector_store.get(
        where={
            "$and": [
                {"file_id": file_hash},
                {"user_id": user_id}
            ]
        },
        include=["metadatas"]
    )

    if existing["ids"]:

        st.info(
            f"{uploaded_file.name} is already uploaded in your account."
        )

        return

    # Save PDF temporarily
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as temp_file:

        temp_file.write(file_bytes)

        temp_path = Path(temp_file.name)

    try:

        # Load PDF
        loader = PyPDFLoader(str(temp_path))

        documents = loader.load()

        if not documents:

            st.warning("No readable pages found.")

            return

        # Split PDF
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

        chunks = splitter.split_documents(documents)

        if not chunks:

            st.warning("No readable text found.")

            return

        # Add metadata
        for chunk in chunks:

            chunk.metadata["source"] = uploaded_file.name

            chunk.metadata["file_id"] = file_hash

            chunk.metadata["user_id"] = user_id

        total_chunks = len(chunks)

        st.write(f"Total chunks: {total_chunks}")

        # Generate unique IDs for each user
        ids = [
            f"{user_id}_{file_hash}_{i}"
            for i in range(total_chunks)
        ]

        batch_size = 10

        progress = st.progress(0)

        status = st.empty()

        # Process batches
        for i in range(0, total_chunks, batch_size):

            batch_chunks = chunks[i:i + batch_size]

            batch_ids = ids[i:i + batch_size]

            completed = min(
                i + batch_size,
                total_chunks
            )

            status.write(
                f"Processing {completed} of {total_chunks} chunks..."
            )

            max_retries = 4

            for attempt in range(max_retries):

                try:

                    vector_store.add_documents(
                        documents=batch_chunks,
                        ids=batch_ids
                    )

                    break

                except Exception as error:

                    error_message = str(error)

                    if (
                        "429" in error_message
                        or "RESOURCE_EXHAUSTED" in error_message
                    ):

                        if attempt == max_retries - 1:
                            raise

                        wait_time = 15 * (2 ** attempt)

                        status.warning(
                            f"API quota reached. "
                            f"Retrying in {wait_time} seconds..."
                        )

                        time.sleep(wait_time)

                    else:

                        raise

            progress.progress(
                completed / total_chunks
            )

            if completed < total_chunks:

                time.sleep(10)

        status.success("PDF processing completed!")

        st.success(
            f"Successfully processed {uploaded_file.name}"
        )

    finally:

        temp_path.unlink(missing_ok=True)


# ==================================================
# 8. DELETE DOCUMENT FUNCTION
# ==================================================

def delete_document(document):

    if document["file_id"]:

        stored = vector_store.get(
            where={
                "$and": [
                    {"file_id": document["file_id"]},
                    {"user_id": user_id}
                ]
            },
            include=["metadatas"]
        )

        ids_to_delete = stored["ids"]

    else:

        ids_to_delete = document["legacy_ids"]

    if ids_to_delete:

        vector_store.delete(
            ids=ids_to_delete
        )

        return True

    return False


# ==================================================
# 9. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("📚 SmartDocs AI")

st.sidebar.caption("Your intelligent PDF assistant")

st.sidebar.write(
    f"Logged in as: **{st.session_state.user['username']}**"
)

st.sidebar.button(
    "Logout",
    use_container_width=True,
    on_click=logout
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "AI Chat",
        "My Documents",
        "Upload PDF"
    ],
    key="navigation_page",
    label_visibility="collapsed"
)

# Chat history section
st.sidebar.divider()

st.sidebar.subheader("💬 Chat History")

st.sidebar.button(
    "➕ New Chat",
    use_container_width=True,
    on_click=start_new_chat
)

conversations = get_conversations(user_id)

if conversations:

    for conversation in conversations:

        conversation_id = conversation[0]
        title = conversation[1]

        col1, col2 = st.sidebar.columns([4, 1])

        with col1:

            st.button(
                title[:25],
                key=f"open_chat_{conversation_id}",
                use_container_width=True,
                on_click=open_conversation,
                args=(conversation_id,)
            )

        with col2:

            st.button(
                "🗑️",
                key=f"remove_chat_{conversation_id}",
                on_click=remove_conversation,
                args=(conversation_id,)
            )

else:

    st.sidebar.caption("No previous conversations.")

st.sidebar.divider()

st.sidebar.caption("Powered by Gemini + LangGraph")


# ==================================================
# 10. DASHBOARD PAGE
# ==================================================

if page == "Dashboard":

    st.title("📊 Dashboard")

    st.write(
        f"Welcome, {st.session_state.user['username']}! "
        "Manage your PDFs and ask questions using AI."
    )

    documents = get_documents()

    total_documents = len(documents)

    total_chunks = sum(
        document["chunks"]
        for document in documents.values()
    )

    total_pages = sum(
        len(document["pages"])
        for document in documents.values()
    )

    # Dashboard metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Documents",
        total_documents
    )

    col2.metric(
        "Total Chunks",
        total_chunks
    )

    col3.metric(
        "Total Pages",
        total_pages
    )

    st.divider()

    st.subheader("📁 Recent Documents")

    if documents:

        for document in list(documents.values())[:5]:

            with st.container(border=True):

                st.write(
                    f"📄 **{document['filename']}**"
                )

                col1, col2 = st.columns(2)

                col1.caption(
                    f"Chunks: {document['chunks']}"
                )

                col2.caption(
                    f"Pages: {len(document['pages'])}"
                )

    else:

        st.info("No documents uploaded yet.")

    st.divider()

    st.subheader("🚀 Quick Actions")

    col1, col2 = st.columns(2)

    with col1:

        st.button(
            "📄 Upload a PDF",
            use_container_width=True,
            on_click=navigate_to_upload
        )

    with col2:

        st.button(
            "💬 Start chatting",
            use_container_width=True,
            on_click=start_new_chat
        )


# ==================================================
# 11. AI CHAT PAGE
# ==================================================

elif page == "AI Chat":

    st.title("💬 AI Chat")

    st.write(
        "Ask questions about your uploaded PDF documents."
    )

    # Get available documents
    documents = get_document_options()

    selected_document_options = list(documents.keys())

    # Restore document selection for existing conversation
    saved_document = st.session_state.active_selected_document

    default_index = 0

    for index, label in enumerate(selected_document_options):

        if documents[label] == saved_document:

            default_index = index

            break

    # Unique widget key for each conversation
    conversation_key = (
        f"chat_document_selector_"
        f"{st.session_state.active_conversation_id}"
    )

    selected_label = st.selectbox(
        "Select document",
        options=selected_document_options,
        index=default_index,
        key=conversation_key
    )

    selected_document = documents[selected_label]

    st.caption(
        f"Searching: {selected_label}"
    )

    st.divider()

    # Display previous messages
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.write(message["content"])

            if message["role"] == "assistant":

                sources = message.get(
                    "sources",
                    []
                )

                if sources:

                    with st.expander("📄 View PDF sources"):

                        for source in sources:

                            st.write(
                                f"**Document:** {source['document']}"
                            )

                            st.write(
                                f"**Page:** {source['page']}"
                            )

    # Chat input
    question = st.chat_input(
        "Ask a question about your PDF..."
    )

    if question:

        # Capture previous conversation history
        chat_history = st.session_state.messages.copy()

        # Create conversation if this is a new chat
        if st.session_state.active_conversation_id is None:

            title = question[:40]

            conversation_id = create_conversation(
                user_id=user_id,
                title=title,
                selected_document=selected_document
            )

            st.session_state.active_conversation_id = conversation_id

        else:

            conversation_id = st.session_state.active_conversation_id

        # Store selected document in session
        st.session_state.active_selected_document = selected_document

        # Display user question
        with st.chat_message("user"):

            st.write(question)

        # Save user question in SQLite
        save_message(
            conversation_id,
            "user",
            question
        )

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        # Generate AI response
        with st.chat_message("assistant"):

            with st.spinner("Searching your documents..."):

                try:

                    result = rag_graph.invoke({

                        "question": question,

                        "context": "",

                        "answer": "",

                        "sources": [],

                        "selected_document": selected_document,

                        "chat_history": chat_history,

                        "user_id": user_id

                    })

                    answer = result["answer"]

                    sources = result.get(
                        "sources",
                        []
                    )

                    st.write(answer)

                    if sources:

                        with st.expander("📄 View PDF sources"):

                            for source in sources:

                                st.write(
                                    f"**Document:** "
                                    f"{source['document']}"
                                )

                                st.write(
                                    f"**Page:** "
                                    f"{source['page']}"
                                )

                    else:

                        st.info(
                            "No matching source information found."
                        )

                except Exception as error:

                    answer = f"Error: {error}"

                    sources = []

                    st.error(answer)

        # Save assistant answer and PDF sources
        save_message(
            conversation_id,
            "assistant",
            answer,
            sources
        )

        st.session_state.messages.append({

            "role": "assistant",

            "content": answer,

            "sources": sources

        })


# ==================================================
# 12. MY DOCUMENTS PAGE
# ==================================================

elif page == "My Documents":

    st.title("📁 My Documents")

    st.write(
        "View and manage your stored PDF documents."
    )

    documents = get_documents()

    st.metric(
        "Total Stored Documents",
        len(documents)
    )

    if not documents:

        st.info("No documents uploaded yet.")

    else:

        for key, document in documents.items():

            with st.container(border=True):

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.write("**PDF Name**")

                    st.write(document["filename"])

                with col2:

                    st.write("**Total Chunks**")

                    st.write(document["chunks"])

                with col3:

                    st.write("**Total Pages**")

                    st.write(len(document["pages"]))

                if st.button(
                    f"🗑️ Delete {document['filename']}",
                    key=f"delete_{key}"
                ):

                    try:

                        deleted = delete_document(document)

                        if deleted:

                            st.success(
                                f"{document['filename']} "
                                "deleted successfully."
                            )

                            st.rerun()

                        else:

                            st.warning(
                                "No matching document chunks found."
                            )

                    except Exception as error:

                        st.error(
                            f"Unable to delete document: {error}"
                        )


# ==================================================
# 13. UPLOAD PDF PAGE
# ==================================================

elif page == "Upload PDF":

    st.title("📄 Upload PDF")

    st.write(
        "Upload PDF documents to your personal knowledge base."
    )

    uploaded_files = st.file_uploader(
        "Choose PDF documents",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button(
        "Process PDFs",
        use_container_width=True
    ):

        if not uploaded_files:

            st.warning(
                "Please select at least one PDF."
            )

        else:

            for uploaded_file in uploaded_files:

                try:

                    process_pdf(uploaded_file)

                except Exception as error:

                    st.error(
                        f"Error processing "
                        f"{uploaded_file.name}: {error}"
                    )

                    st.warning(
                        "Check your Gemini API quota and try again."
                    )

    st.divider()

    st.subheader("Upload Instructions")

    st.write("""
    1. Select one or more PDF documents.
    2. Click Process PDFs.
    3. Wait for embedding and storage to complete.
    4. Open AI Chat to ask questions about your PDF documents.
    """)


# ==================================================
# 14. SIDEBAR FOOTER
# ==================================================

st.sidebar.divider()

st.sidebar.caption(
    "SmartDocs AI | Built with Python, LangGraph, "
    "Gemini, ChromaDB and Streamlit"
)
