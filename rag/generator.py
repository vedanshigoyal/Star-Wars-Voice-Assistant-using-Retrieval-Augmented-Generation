# rag/generator.py
import os
from groq import Groq
from dotenv import load_dotenv
from rag.retriever import retrieve
from config import (
    SYSTEM_PROMPT, NO_ANSWER, SIMILARITY_THRESHOLD,
    TOP_K, MAX_HISTORY_TURNS, LLM_MODEL, LLM_TEMPERATURE, LLM_MAX_TOKENS,
)

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def build_context(chunks: list[dict]) -> str:
    parts = []
    for chunk in chunks:
        parts.append(f"[Source: {chunk['source']}]\n{chunk['text']}")
    return "\n\n---\n\n".join(parts)


def format_history(history: list[dict]) -> list[dict]:
    messages = []
    for turn in history:
        messages.append({
            "role": turn["role"],
            "content": turn["content"]
        })
    return messages


def answer(query: str, chat_history: list[dict] = []) -> tuple[str, list[dict]]:
    chunks = retrieve(query, top_k=TOP_K)

    good_chunks = [c for c in chunks if c["score"] >= SIMILARITY_THRESHOLD]

    if not good_chunks:
        reply = NO_ANSWER
        chat_history.append({"role": "user", "content": query})
        chat_history.append({"role": "assistant", "content": reply})
        return reply, chat_history

    context = build_context(good_chunks)

    messages = [
        {
            "role": "system",
            "content": f"{SYSTEM_PROMPT}\n\nCONTEXT:\n{context}"
        }
    ]

    messages.extend(format_history(chat_history))
    messages.append({"role": "user", "content": query})

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=messages,
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS
    )
    reply = response.choices[0].message.content.strip()

    chat_history.append({"role": "user", "content": query})
    chat_history.append({"role": "assistant", "content": reply})
    if len(chat_history) > MAX_HISTORY_TURNS:
        chat_history = chat_history[-MAX_HISTORY_TURNS:]

    return reply, chat_history


if __name__ == "__main__":
    history = []
    test_questions = [
        "Who created Star Wars?",
        "What is the Force?",
        "Tell me about Darth Vader",
        "Who trained him?",
        "What is the Death Star?",
        "Who is the president of India?",
    ]

    for q in test_questions:
        print(f"\n🧑 {q}")
        reply, history = answer(q, history)
        print(f"🤖 {reply}")
