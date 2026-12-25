
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Step 1: Find PDF
BASE_DIR = Path(__file__).resolve().parent.parent

file_path = BASE_DIR / "data" / "documents" / "python_notes.pdf"

# Step 2: Load PDF
loader = PyPDFLoader(str(file_path))

documents = loader.load()

print("Total PDF pages:", len(documents))

# Step 3: Create text splitter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=20
)

# Step 4: Split documents
chunks = text_splitter.split_documents(documents)

# Step 5: Display total chunks
print("\nTotal chunks:", len(chunks))

# Step 6: Display each chunk
for i, chunk in enumerate(chunks):

    print("\nChunk:", i + 1)

    print("Content:", chunk.page_content)

    print("Metadata:", chunk.metadata)
