# Chatbot-With-Real-Memory
Build a conversational assistant that remembers information across turns and sessions. A study planner could recall topics a student struggled with, while a customer-support bot could retain relevant account context

run using the python -m streamlit run chatbot.py
A Chatbot With Real Memory
Build a conversational assistant that remembers information across turns and sessions. A study planner could recall topics a student struggled with, while a customer-support bot could retain relevant account context.

What you’ll learn: Conversation state, context-window budgeting, summarising older turns, short- and long-term memory, retrieving stored user facts, streaming responses, and handling context limits.

Stack: A hosted chat model or Llama/Qwen through Ollama, Postgres/SQLite for chat history, a vector store for long-term facts, FastAPI with WebSocket/SSE, and Streamlit, Next.js, or React for the UI.


What it proves to a hiring team: You understand that memory is an engineering decision, not a built-in model feature, and have considered how the system behaves as conversations grow.

The upgrade: Track tokens per conversation and compare naive full-history prompting with your summarisation strategy, then add the cost graph to your README.

As you build the chatbot, think about what you want it to remember and when that information should come back into the conversation. You can keep recent messages in the active context, summarise older parts of the conversation as it grows, and store useful facts separately when they need to be available in a later session. You’ll also need to decide how much of that information to send back to the model with each request, since keeping the entire history will increase token usage and cost.
do this project step by stepcode english to telugu undestandable explain why to do this project and how t is helpful in applying in job if ai career
