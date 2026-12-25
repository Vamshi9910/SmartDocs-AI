
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

# Step 1: Get project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Step 2: Load API key
load_dotenv(BASE_DIR / ".env")

# Step 3: Initialize embedding model
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Step 4: Connect to existing ChromaDB
db_path = BASE_DIR / "vectorstore" / "chroma_db"

vector_store = Chroma(
    collection_name="smartdocs_collection",
    embedding_function=embeddings,
    persist_directory=str(db_path)
)

# Step 5: Ask user for a question
question = input("Ask a question about your PDF: ")

# Step 6: Search similar documents
results = vector_store.similarity_search_with_score(
    question,
    k=3
)

# Step 7: Display results
print("\nRetrieved documents:\n")

for i, (document, score) in enumerate(results):

    print(f"\nResult {i + 1}")

    print("Content:", document.page_content)

    print("Page:", document.metadata.get("page"))

    print("Similarity distance:", score)
