# rag/retriever.py
import os
import chromadb
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
chroma_client = chromadb.PersistentClient(path="./chroma_db")
EMBEDDING_MODEL = "models/gemini-embedding-001"
COLLECTION_NAME = "starwars"


def get_query_embedding(text: str) -> list[float]:
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY")  # query, not document
    )
    return response.embeddings[0].values


def retrieve(query: str, top_k: int = 5) -> list[dict]:
    collection = chroma_client.get_collection(COLLECTION_NAME)
    query_embedding = get_query_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        chunks.append({
            "text": doc,
            "source": meta["source"],
            "score": round(1 - dist, 3)  # cosine similarity (higher = better)
        })

    return chunks


if __name__ == "__main__":
    query = "Who is Darth Vader?"
    results = retrieve(query)
    print(f"Query: {query}\n")
    for i, r in enumerate(results):
        print(f"[{i+1}] Score: {r['score']} | Source: {r['source']}")
        print(f"     {r['text'][:150]}...\n")