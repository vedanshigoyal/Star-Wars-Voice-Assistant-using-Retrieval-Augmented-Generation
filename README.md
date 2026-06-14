# 🌌 Star Wars Voice Assistant using Retrieval-Augmented Generation (RAG)

An AI-powered voice assistant that answers questions about the **Star Wars universe** using a Retrieval-Augmented Generation (RAG) pipeline. The system combines **speech recognition, semantic search, large language models, and text-to-speech synthesis** to enable natural voice conversations.

---

## ✨ Features

* 🎙️ Voice-based interaction (Speech-to-Text)
* 🧠 Retrieval-Augmented Generation (RAG)
* 💬 Multi-turn contextual conversations
* 🔎 Semantic search using vector embeddings
* 🚫 Hallucination prevention with similarity thresholding
* 🔊 Natural speech synthesis with ElevenLabs
* 🌌 Interactive Star Wars-inspired UI
* 📈 Real-time waveform visualization
* ⏸️ User interruption during response playback
* 🎯 Voice Activity Detection (VAD)
* 🔄 Conversation reset and exit commands
* 🧹 Automatic temporary audio cleanup

---

# System Architecture

```text
                 User Speech
                      │
                      ▼
            Deepgram Speech-to-Text
                      │
                      ▼
               Query Embedding
                      │
                      ▼
                 ChromaDB Search
                      │
                      ▼
          Top Relevant Context Chunks
                      │
                      ▼
             Groq Llama-3.3-70B LLM
                      │
                      ▼
               Response Generation
                      │
                      ▼
             ElevenLabs Text-to-Speech
                      │
                      ▼
                  Audio Response
```

---

# Tech Stack

### Backend

* Python
* FastAPI
* Uvicorn

### Frontend

* HTML
* CSS
* JavaScript

### Large Language Model

* Groq API
* Llama-3.3-70B-Versatile

### Vector Database

* ChromaDB

### Embeddings

* Google Gemini Embedding API

### Speech Recognition

* Deepgram Nova-2

### Text-to-Speech

* ElevenLabs

### Web Scraping

* BeautifulSoup
* Requests

### Audio Processing

* PyAudio
* Pygame

---

# Project Structure

```text
starwars-voice-rag/
│
├── app.py                    # CLI voice assistant
├── server.py                 # FastAPI backend
├── index.html                # Frontend interface
│
├── rag/
│   ├── generator.py          # LLM response generation
│   └── retriever.py          # Vector search
│
├── voice/
│   ├── stt.py                # Speech-to-text
│   └── tts.py                # Text-to-speech
│
├── ingest/
│   ├── scraper.py            # Wikipedia scraper
│   └── embed_store.py        # Build vector database
│
├── chroma_db/                # Chroma vector store
├── tmp_audio/                # Generated audio files
├── .env
└── requirements.txt
```

---

# Working Pipeline

## 1. Knowledge Base Construction

* Scrapes Star Wars information from Wikipedia.
* Removes unnecessary HTML content.
* Splits text into overlapping chunks.
* Generates embeddings using Gemini.
* Stores embeddings in ChromaDB.

```text
Wikipedia
    ↓
Scraper
    ↓
Chunking
    ↓
Gemini Embeddings
    ↓
ChromaDB
```

---

## 2. Query Processing

When a user asks a question:

1. Speech is converted to text using Deepgram.
2. The query is embedded.
3. Similar chunks are retrieved from ChromaDB.
4. Low-confidence chunks are filtered.
5. Context is passed to Groq's Llama-3.3-70B model.
6. A grounded response is generated.
7. ElevenLabs converts the response to speech.

---

# Hallucination Prevention

The assistant follows strict rules:

* Answers only from retrieved knowledge.
* Does not fabricate facts.
* Rejects unknown questions.
* Maintains conversational context.
* Filters irrelevant chunks using similarity scores.

If no relevant information exists, the assistant responds:

```text
"I don't have information about that in my Star Wars database."
```

---

# Voice Activity Detection (VAD)

The assistant automatically detects:

* Speech start
* Speech end
* Silence intervals
* User interruptions

This enables completely hands-free conversations.

---

# Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/starwars-voice-rag.git
cd starwars-voice-rag
```

---

## Create Virtual Environment

```bash
python -m venv venv
```

Activate environment:

Windows

```bash
venv\Scripts\activate
```

Linux/Mac

```bash
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key
DEEPGRAM_API_KEY=your_deepgram_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key
```

---

# Build Vector Database

```bash
python ingest/embed_store.py
```

This:

* Scrapes Star Wars Wikipedia pages
* Creates text chunks
* Generates embeddings
* Stores vectors inside ChromaDB

---

# Run Backend

```bash
uvicorn server:app --reload --port 8000
```

---

# Launch Frontend

Open:

```text
http://localhost:8000
```

---

# Example Questions

```text
Who created Star Wars?

What is the Force?

Who trained Darth Vader?

Tell me about the Death Star.

Who is Luke Skywalker?

What happened during the Clone Wars?
```

---

# Future Enhancements

* Character-specific voices
* Streaming responses
* LangChain integration
* LangGraph workflows
* Hybrid search (BM25 + Vector Search)
* Persistent memory
* Multi-modal support
* Docker deployment
* Cloud hosting

---

# Screenshots

Add screenshots here:

```markdown
![UI](images/ui.png)

![Conversation](images/conversation.png)
```

---

# Acknowledgements

* Groq
* Google Gemini
* ChromaDB
* Deepgram
* ElevenLabs
* FastAPI
* BeautifulSoup
* Wikipedia

---

## May the Force be with you. ⭐
