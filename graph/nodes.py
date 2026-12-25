
import os
from pathlib import Path
from dotenv import load_dotenv

from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI
)

from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate


# ==================================================
# 1. DEBUG SETTINGS
# ==================================================

DEBUG = False


def debug_print(*args, **kwargs):

    if DEBUG:
        print(*args, **kwargs)


# ==================================================
# 2. ENVIRONMENT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


# ==================================================
# 3. GEMINI EMBEDDINGS
# ==================================================

embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)


# ==================================================
# 4. CHROMADB CONNECTION
# ==================================================

vector_store = Chroma(
    collection_name="smartdocs_collection",
    embedding_function=embeddings,
    persist_directory=str(
        BASE_DIR / "vectorstore" / "chroma_db"
    )
)


# ==================================================
# 5. GEMINI CHAT MODEL
# ==================================================

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)


# ==================================================
# 6. QUERY REWRITING PROMPT
# ==================================================

rewrite_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """You are a question rewriting assistant.

        Your task is to convert follow-up questions
        into complete standalone questions.

        Rules:

        1. Use conversation history to understand the question.
        2. Resolve words such as it, they, this and that.
        3. Preserve the original meaning.
        4. Do not answer the question.
        5. Do not add information that is not in the conversation.
        6. If the question is already complete, return it unchanged.
        7. Return only the rewritten question.
        """
    ),

    (
        "human",
        """Conversation history:

        {history}

        Latest question:

        {question}

        Rewritten question:"""
    )

])


rewrite_chain = rewrite_prompt | model


# ==================================================
# 7. ANSWER GENERATION PROMPT
# ==================================================

answer_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """You are SmartDocs AI, an intelligent PDF assistant.

        Follow these instructions carefully:

        1. Answer questions directly and naturally.
        2. Use only the retrieved PDF context for factual answers.
        3. Use conversation history to understand follow-up questions.
        4. Never introduce unrelated topics.
        5. Do not confuse different technologies.
        6. Do not invent facts.
        7. If the retrieved context does not contain the answer,
           respond: "I couldn't find this information."
        8. Never begin with:
           - Based on the provided document
           - According to the PDF
           - According to the document
        9. Explain answers clearly and simply.
        10. Use bullet points when presenting multiple features.
        """
    ),

    (
        "human",
        """Conversation history:

        {history}

        Retrieved PDF information:

        {context}

        Current question:

        {question}

        Provide a direct and relevant answer."""
    )

])


answer_chain = answer_prompt | model


# ==================================================
# 8. FORMAT CONVERSATION HISTORY
# ==================================================

def format_history(chat_history):

    history_text = ""

    for message in chat_history[-6:]:

        history_text += (
            f"{message['role']}: "
            f"{message['content']}\n"
        )

    return history_text


# ==================================================
# 9. QUERY REWRITING NODE
# ==================================================

def rewrite_query_node(state):

    chat_history = state.get(
        "chat_history",
        []
    )

    history_text = format_history(chat_history)

    response = rewrite_chain.invoke({

        "history": history_text,

        "question": state["question"]

    })

    standalone_question = response.text.strip()

    if not standalone_question:
        standalone_question = state["question"]

    debug_print("\n========== QUERY REWRITING ==========")

    debug_print(
        "Original question:",
        state["question"]
    )

    debug_print(
        "Rewritten question:",
        standalone_question
    )

    debug_print("=====================================")

    return {
        "standalone_question": standalone_question
    }


# ==================================================
# 10. RETRIEVE NODE
# ==================================================

def retrieve_node(state):

    question = state.get(
        "standalone_question"
    ) or state["question"]

    selected_document = state.get(
        "selected_document",
        "All documents"
    )

    user_id = state.get("user_id")

    if user_id is None:

        raise ValueError(
            "User authentication is required for retrieval."
        )

    # User-specific filter
    if selected_document == "All documents":

        user_filter = {
            "user_id": user_id
        }

    else:

        user_filter = {
            "$and": [
                {"user_id": user_id},
                {"source": selected_document}
            ]
        }

    # Retrieve relevant chunks
    results = vector_store.max_marginal_relevance_search(
    question,
    k=6,
    fetch_k=20,
    lambda_mult=0.7,
    filter=user_filter
)

    # Debug retrieval information
    debug_print("\n========== RETRIEVAL DEBUG ==========")

    debug_print(
        "Original question:",
        state["question"]
    )

    debug_print(
        "Search question:",
        question
    )

    debug_print(
        "User ID:",
        user_id
    )

    debug_print(
        "Selected document:",
        selected_document
    )

    debug_print(
        "Retrieved chunks:",
        len(results)
    )

    for index, doc in enumerate(results):

        debug_print(f"\nChunk {index + 1}")

        debug_print(
            "Source:",
            doc.metadata.get("source")
        )

        debug_print(
            "Page:",
            doc.metadata.get("page")
        )

        debug_print(
            "Content:",
            doc.page_content
        )

    debug_print("\n=====================================")

    # Combine retrieved text
    context = "\n\n".join(
        doc.page_content
        for doc in results
    )

    # Collect source information
    sources = []

    for doc in results:

        source_name = Path(
            doc.metadata.get(
                "source",
                "Unknown document"
            )
        ).name

        page_number = doc.metadata.get(
            "page",
            0
        )

        source_info = {
            "document": source_name,
            "page": page_number + 1
        }

        if source_info not in sources:
            sources.append(source_info)

    return {
        "context": context,
        "sources": sources
    }


# ==================================================
# 11. GENERATE ANSWER NODE
# ==================================================

def generate_node(state):

    chat_history = state.get(
        "chat_history",
        []
    )

    history_text = format_history(chat_history)

    response = answer_chain.invoke({

        "history": history_text,

        "context": state["context"],

        "question": state.get(
            "standalone_question"
        ) or state["question"]

    })

    answer = response.text

    debug_print("\n========== GENERATED ANSWER ==========")

    debug_print(answer)

    debug_print("======================================")

    return {
        "answer": answer
    }
