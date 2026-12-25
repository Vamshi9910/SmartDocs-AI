# SmartDocs AI – Intelligent PDF RAG Chatbot

An AI-powered document assistant that allows users to upload PDF documents and ask questions using natural language. Built with Python, LangChain, LangGraph, Gemini, ChromaDB, and Streamlit.

## Project Overview

SmartDocs AI uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded PDF documents and generate context-aware answers using Google's Gemini model.

Users can register, upload PDFs, select documents, ask questions, and revisit previous conversations.

## Features

- **User Authentication:** User registration and login with password hashing.
- **PDF Upload:** Upload and process PDF documents.
- **Document Processing:** Extract text and split it into smaller chunks.
- **Text Embeddings:** Generate vector embeddings using Gemini.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.
- **Semantic Search:** Retrieve relevant document chunks.
- **MMR Retrieval:** Improve retrieval diversity and reduce redundant chunks.
- **RAG Pipeline:** Generate answers using retrieved PDF context.
- **LangGraph Workflow:** Organize query rewriting, retrieval, and answer generation.
- **Conversation Memory:** Understand follow-up questions.
- **Chat History:** Save and reopen previous conversations using SQLite.
- **Document Management:** View and delete uploaded documents.
- **Source References:** Display document names and page numbers.
- **Docker Support:** Run the application inside a Docker container.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM | Google Gemini |
| AI Framework | LangChain |
| Workflow Orchestration | LangGraph |
| Embeddings | Gemini Embeddings |
| Vector Database | ChromaDB |
| Database | SQLite |
| PDF Processing | PyPDF |
| Text Splitting | RecursiveCharacterTextSplitter |
| Containerization | Docker |
| Version Control | Git, GitHub |

## System Architecture

![SmartDocs AI Architecture](mermaid-diagram.png)

```text
                 User
                   |
                   v
            Streamlit UI
                   |
           User Authentication
                   |
                   v
              PDF Upload
                   |
                   v
             PDF Loader
                   |
                   v
             Text Splitting
                   |
                   v
           Gemini Embeddings
                   |
                   v
              ChromaDB
                   |
                   |
User Question ------+
       |
       v
   LangGraph Workflow
       |
       v
   Query Rewriting
       |
       v
   MMR Retrieval
       |
       v
  Relevant PDF Context
       |
       v
   Gemini LLM
       |
       v
  Contextual Answer
       |
       v
  Streamlit Chat UI

SQLite:
- User Accounts
- Conversation History
- Chat Messages
```

## Project Structure

```text
smartdoc-ai/
│
├── auth/
│   ├── __init__.py
│   ├── authentication.py
│   └── auth_ui.py
│
├── graph/
│   ├── __init__.py
│   ├── state.py
│   ├── nodes.py
│   └── workflow.py
│
├── history/
│   ├── __init__.py
│   └── database.py
│
├── ingestion/
│
├── rag/
│
├── vectorstore/
│
├── streamlit_app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/smartdocs-ai.git
cd smartdocs-ai
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Get your API key from Google AI Studio:

https://aistudio.google.com/apikey

### 5. Run the application

```bash
streamlit run streamlit_app.py
```

Open:

```text
http://localhost:8501
```

## Docker Setup

### Build Docker image

```bash
docker build -t smartdocs-ai .
```

### Run Docker container

```bash
docker run -d \
  --name smartdocs-container \
  -p 8502:8501 \
  --env-file .env \
  smartdocs-ai:latest
```

Open:

```text
http://localhost:8502
```

### View container logs

```bash
docker logs smartdocs-container
```

### Stop container

```bash
docker stop smartdocs-container
```

## How RAG Works

1. User uploads a PDF document.
2. PyPDF extracts text from the PDF.
3. RecursiveCharacterTextSplitter divides text into chunks.
4. Gemini Embeddings converts text chunks into vectors.
5. ChromaDB stores the vectors.
6. User submits a question.
7. LangGraph rewrites the question using conversation history.
8. MMR retrieves relevant and diverse document chunks.
9. Retrieved context is passed to Gemini.
10. Gemini generates an answer based on the document context.
11. Streamlit displays the answer with source references.

## Future Improvements

- PDF preview inside the application.
- Streaming AI responses.
- Improved source citations.
- User feedback and answer evaluation.
- Production-grade authentication.
- Cloud-based persistent database and vector storage.

## Important Notes

This project is designed as a learning and portfolio demonstration.

- Local SQLite and ChromaDB storage are used.
- Cloud deployments without persistent storage may lose uploaded data and conversation history after restarts.
- API keys must be configured securely through environment variables.
- Production deployment requires additional authentication and infrastructure security.

## Author

**Vamshi Nerella**

B.Tech – Computer Science and Engineering (Data Science)

GitHub: https://github.com/Vamshi9910

---

*SmartDocs AI – Chat with your documents using Retrieval-Augmented Generation.*
