
import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

# Step 1: Load environment variables
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

# Step 2: Initialize Gemini
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=api_key
)

# Step 3: Create prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful AI teacher. Explain everything in simple words."),
    ("human", "{question}")
])

# Step 4: Create chain
chain = prompt | model

# Step 5: Start chatbot
print("\nWelcome to SmartDocs AI!")
print("Type 'exit' to close the chatbot.\n")

while True:

    question = input("You: ")

    if question.lower() == "exit":
        print("Chatbot closed!")
        break

    # Send question to Gemini
    response = chain.invoke({
        "question": question
    })

    # Display answer
    print("\nAI:", response.text)
    print()
