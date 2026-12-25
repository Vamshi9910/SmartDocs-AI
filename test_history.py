
from history.database import (
    create_tables,
    create_conversation,
    save_message,
    get_conversations,
    get_messages
)

create_tables()

# Test conversation
conversation_id = create_conversation(
    user_id=1,
    title="Python Learning",
    selected_document="python_notes.pdf"
)

# Save messages
save_message(
    conversation_id,
    "user",
    "What are Python functions?"
)

save_message(
    conversation_id,
    "assistant",
    "Python functions are reusable blocks of code."
)

# Display conversations
print("Conversations:")
print(get_conversations(1))

# Display messages
print("\nMessages:")
print(get_messages(conversation_id))
