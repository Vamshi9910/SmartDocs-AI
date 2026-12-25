
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

# Step 1: Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

pdf_path = BASE_DIR / "data" / "documents" / "python_notes.pdf"

db_path = BASE_DIR / "vectorstore" / "chroma_db"

# Step 2: Load PDF
loader = PyPDFLoader(str(pdf_path))
documents = loader.load()

# Step 3: Split PDF into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=20
)

chunks = text_splitter.split_documents(documents)

print("Total chunks:", len(chunks))

# Step 4: Initialize Gemini embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Step 5: Create ChromaDB vector store
vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    collection_name="smartdocs_collection",
    persist_directory=str(db_path)
)

# Step 6: Verify stored documents
print("\nVectors stored successfully!")

print("Total stored chunks:", vector_store._collection.count())

print("Database location:", db_path)
    