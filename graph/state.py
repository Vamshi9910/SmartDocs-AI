
from typing import TypedDict


class GraphState(TypedDict):

    question: str

    standalone_question: str

    context: str

    answer: str

    sources: list[dict]

    selected_document: str

    chat_history: list[dict]

    user_id: int
