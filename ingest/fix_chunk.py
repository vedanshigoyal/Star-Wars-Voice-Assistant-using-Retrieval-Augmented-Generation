# fix_chunk.py
import os
import time
import chromadb
from google import genai
from google.genai import types
from dotenv import load_dotenv
from ingest.scraper import load_all_pages

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
chroma_client = chromadb.PersistentClient(path="./chroma_db")
EMBEDDING_MODEL = "models/gemini-embedding-001"
FAILED_INDEX = 80  # the chunk that failed

def get_embedding(text: str) -> list[float]:
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
    )
    return response.embeddings[0].values

chunks = load_all_pages()
collection = chroma_client.get_collection("starwars")

chunk = chunks[FAILED_INDEX]
print(f"Retrying chunk {FAILED_INDEX}: [{chunk['source']}]")
print(f"Text preview: {chunk['text'][:100]}...")

time.sleep(3)  # wait before hitting API
try:
    embedding = get_embedding(chunk["text"])
    collection.add(
        ids=[chunk["chunk_id"]],
        embeddings=[embedding],
        documents=[chunk["text"]],
        metadatas=[{"source": chunk["source"]}]
    )
    print(f"\n✅ Chunk {FAILED_INDEX} added! Total in DB: {collection.count()}")
except Exception as e:
    print(f"❌ Still failing: {e}")