
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI
)
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Gemini embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Connect to existing ChromaDB
db_path = BASE_DIR / "vectorstore" / "chroma_db"

vector_store = Chroma(
    collection_name="smartdocs_collection",
    embedding_function=embeddings,
    persist_directory=str(db_path)
)

# Gemini chat model
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Prompt template
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are a helpful PDF assistant.
        Answer the question using only the provided context.
        If the answer is not available in the context,
        say: I could not find this information in the PDF."""
    ),
    (
        "human",
        """Context:
        {context}

        Question:
        {question}"""
    )
])

# RAG chain
chain = prompt | model

while True:
    question = input("\nAsk a question about your PDF: ")

    if question.lower() == "exit":
        print("Chatbot closed!")
        break

    # Retrieve relevant chunks
    results = vector_store.similarity_search(
        question,
        k=3
    )

    # Combine retrieved content
    context = "\n\n".join(
        document.page_content for document in results
    )

    # Generate answer
    response = chain.invoke({
        "context": context,
        "question": question
    })

    print("\nAI Answer:")
    print(response.text)
