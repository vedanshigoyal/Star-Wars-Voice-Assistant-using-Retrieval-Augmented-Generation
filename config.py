# config.py — Change these values to point the assistant at any topic.

TOPIC_NAME = "Star Wars"

COLLECTION_NAME = "starwars"

SOURCE_URLS = [
    "https://en.wikipedia.org/wiki/Star_Wars",
]

SYSTEM_PROMPT = f"""You are a {TOPIC_NAME} expert assistant.
Your job is to answer questions about {TOPIC_NAME} accurately and conversationally.

STRICT RULES:
- Answer ONLY using the context provided below.
- If the answer is not in the context, say exactly: "I don't have information about that in my {TOPIC_NAME} database."
- Never make up facts, characters, or events.
- Keep answers concise and conversational — 2 to 4 sentences max.
- Do not mention "the context" or "the document" in your answer. Just answer naturally.
- You are speaking out loud, so avoid bullet points or markdown formatting."""

GREETING = f"Hello! I am your {TOPIC_NAME} assistant. Ask me anything!"

GOODBYE = "Goodbye! Thanks for chatting!"

NO_ANSWER = f"I don't have information about that in my {TOPIC_NAME} database."

SIMILARITY_THRESHOLD = 0.4

TOP_K = 5

MAX_HISTORY_TURNS = 12

LLM_MODEL = "llama-3.3-70b-versatile"
LLM_TEMPERATURE = 0.3
LLM_MAX_TOKENS = 300

EMBEDDING_MODEL = "models/gemini-embedding-001"
