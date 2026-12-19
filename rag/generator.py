# rag/generator.py
import os
from groq import Groq
from dotenv import load_dotenv
from rag.retriever import retrieve

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
GROQ_MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = """You are a Star Wars expert assistant.
Your job is to answer questions about Star Wars accurately and conversationally.

STRICT RULES:
- Answer ONLY using the context provided below.
- If the answer is not in the context, say exactly: "I don't have information about that in my Star Wars database."
- Never make up facts, characters, or events.
- Keep answers concise and conversational — 2 to 4 sentences max.
- Do not mention "the context" or "the document" in your answer. Just answer naturally.
- You are speaking out loud, so avoid bullet points or markdown formatting."""


def build_context(chunks: list[dict]) -> str:
    parts = []
    for chunk in chunks:
        parts.append(f"[Source: {chunk['source']}]\n{chunk['text']}")
    return "\n\n---\n\n".join(parts)


def format_history(history: list[dict]) -> list[dict]:
    """Convert our history format to Groq messages format."""
    messages = []
    for turn in history:
        messages.append({
            "role": turn["role"],
            "content": turn["content"]
        })
    return messages


def answer(query: str, chat_history: list[dict] = []) -> tuple[str, list[dict]]:
    # Step 1: retrieve relevant chunks
    chunks = retrieve(query, top_k=5)

    # Step 2: filter low-confidence chunks
    good_chunks = [c for c in chunks if c["score"] >= 0.4]

    if not good_chunks:
        reply = "I don't have information about that in my Star Wars database."
        chat_history.append({"role": "user", "content": query})
        chat_history.append({"role": "assistant", "content": reply})
        return reply, chat_history

    # Step 3: build context
    context = build_context(good_chunks)

    # Step 4: build messages for Groq
    messages = [
        {
            "role": "system",
            "content": f"{SYSTEM_PROMPT}\n\nCONTEXT:\n{context}"
        }
    ]

    # Add conversation history
    messages.extend(format_history(chat_history))

    # Add current question
    messages.append({"role": "user", "content": query})

    # Step 5: call Groq
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.3,
        max_tokens=300
    )
    reply = response.choices[0].message.content.strip()

    # Step 6: update history (keep last 12 turns)
    chat_history.append({"role": "user", "content": query})
    chat_history.append({"role": "assistant", "content": reply})
    if len(chat_history) > 12:
        chat_history = chat_history[-12:]

    return reply, chat_history


if __name__ == "__main__":
    history = []
    test_questions = [
        "Who created Star Wars?",
        "What is the Force?",
        "Tell me about Darth Vader",
        "Who trained him?",
        "What is the Death Star?",
        "Who is the president of India?",  # hallucination guard test
    ]

    for q in test_questions:
        print(f"\n🧑 {q}")
        reply, history = answer(q, history)
        print(f"🤖 {reply}")