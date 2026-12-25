
from langchain_community.document_loaders import PyPDFLoader

# Step 1: PDF file location
file_path = "data/documents/python_notes.pdf"

# Step 2: Create PDF loader
loader = PyPDFLoader(file_path)

# Step 3: Read PDF
documents = loader.load()

# Step 4: Print total pages
print("Total pages:", len(documents))

# Step 5: Display extracted content
for document in documents:
    print("\nPage number:", document.metadata["page"])

    print("PDF content:")
    print(document.page_content)

    print("Metadata:")
    print(document.metadata)
