
from langgraph.graph import StateGraph, START, END

from graph.state import GraphState

from graph.nodes import (
    rewrite_query_node,
    retrieve_node,
    generate_node
)


workflow = StateGraph(GraphState)

workflow.add_node(
    "rewrite_query",
    rewrite_query_node
)

workflow.add_node(
    "retrieve",
    retrieve_node
)

workflow.add_node(
    "generate",
    generate_node
)

workflow.add_edge(
    START,
    "rewrite_query"
)

workflow.add_edge(
    "rewrite_query",
    "retrieve"
)

workflow.add_edge(
    "retrieve",
    "generate"
)

workflow.add_edge(
    "generate",
    END
)

rag_graph = workflow.compile()
