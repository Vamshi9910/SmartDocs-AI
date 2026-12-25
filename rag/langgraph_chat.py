from graph.workflow import rag_graph

while True:
    question = input("\nAsk a question about your PDF: ")

    if question.lower() == "exit":
        print("Chatbot closed!")
        break

    result = rag_graph.invoke({
        "question": question,
        "context": "",
        "answer": ""
    })

    print("\nAI Answer:")
    print(result["answer"])