
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# Step 1: Load API key
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

# Step 2: Load PDF
file_path = BASE_DIR / "data" / "documents" / "python_notes.pdf"

loader = PyPDFLoader(str(file_path))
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

# Step 5: Convert first chunk into vector
vector = embeddings.embed_query(chunks[0].page_content)

# Step 6: Display vector information
print("\nEmbedding generated successfully!")

print("Vector type:", type(vector))

print("Vector dimensions:", len(vector))

print("First 10 values:", vector[:10])
