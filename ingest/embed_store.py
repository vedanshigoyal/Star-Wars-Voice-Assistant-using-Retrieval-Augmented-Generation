# ingest/embed_store.py
import os
import time
import chromadb
from google import genai
from google.genai import types
from dotenv import load_dotenv
from ingest.scraper import load_all_pages
from config import COLLECTION_NAME, EMBEDDING_MODEL

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
chroma_client = chromadb.PersistentClient(path="./chroma_db")


def get_embedding(text: str, retries: int = 5) -> list[float]:
    for attempt in range(retries):
        try:
            response = client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=text,
                config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
            )
            return response.embeddings[0].values
        except Exception as e:
            if "429" in str(e):
                wait = 2 ** attempt
                print(f"    Rate limited. Waiting {wait}s before retry {attempt+1}/{retries}...")
                time.sleep(wait)
            else:
                raise e
    raise Exception(f"Failed after {retries} retries")


def build_vector_store():
    try:
        chroma_client.delete_collection(COLLECTION_NAME)
        print("Deleted old collection.")
    except:
        pass

    collection = chroma_client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    chunks = load_all_pages()
    print(f"\nEmbedding and storing {len(chunks)} chunks using Gemini...")
    failed = []

    for i, chunk in enumerate(chunks):
        try:
            embedding = get_embedding(chunk["text"])
            collection.add(
                ids=[chunk["chunk_id"]],
                embeddings=[embedding],
                documents=[chunk["text"]],
                metadatas=[{"source": chunk["source"]}]
            )
            if (i + 1) % 10 == 0:
                print(f"  ✓ Stored {i + 1}/{len(chunks)} chunks...")

            time.sleep(0.5)

        except Exception as e:
            print(f"  ✗ Permanently failed chunk {i}: {e}")
            failed.append(i)

    print(f"\n✅ Vector store built with {collection.count()} chunks!")
    if failed:
        print(f"⚠ {len(failed)} chunks permanently failed: {failed}")
    else:
        print("🎉 All chunks stored successfully!")


if __name__ == "__main__":
    build_vector_store()
