# AI-Powered Document Summarization and Voice Generation System

Production-ready local FastAPI + React system for uploading documents, extracting structured text, cleaning with PySpark, chunking, embedding, storing vectors in Pinecone, summarizing with Groq `llama-3.3-70b-versatile`, and generating MP3 narration with gTTS.

## Architecture

```text
User Upload
  -> Document Parsing
  -> PySpark Cleaning
  -> LangChain Chunking
  -> MiniLM Embeddings
  -> Pinecone Vector Storage
  -> Groq Map-Reduce Summarization
  -> Multi-Level Summary
  -> gTTS Audio Output
```

## Project Structure

```text
backend/
  app.py
  routes/
  parsers/
  summarizer/
  spark_pipeline/
  vector_db/
  tts/
  utils/
  requirements.txt
frontend/
  src/
  public/
uploads/
outputs/
docs/API.md
.env.example
README.md
```

## Backend Setup

Python 3.10 or newer is recommended.

```powershell
cd D:\Capstone\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item ..\.env.example .env
```

Edit `backend/.env`:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_BASE_URL=https://api.groq.com/openai/v1
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX=document-summaries
```

Start the API:

```powershell
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

API docs are available at `http://localhost:8000/docs`.

## Frontend Setup

```powershell
cd D:\Capstone\frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173`.

## Features

- Upload PDF, DOCX, TXT, and PPTX files.
- Extract text, titles, headings, metadata, and tables where supported by the parser.
- Clean text through a Spark DataFrame pipeline with unicode normalization, lowercasing, whitespace normalization, special character removal, duplicate removal, and stopword removal.
- Chunk documents with `RecursiveCharacterTextSplitter` using `chunk_size=800` and `chunk_overlap=150`.
- Generate embeddings with `sentence-transformers/all-MiniLM-L6-v2`.
- Store vectors in Pinecone when `PINECONE_API_KEY` is configured.
- Summarize with Groq `llama-3.3-70b-versatile` using map-reduce summarization.
- Produce short, medium, and detailed executive summaries.
- Generate multilingual-ready MP3 narration with gTTS.
- Store uploads in `uploads/` and generated summaries/audio in `outputs/`.
- Includes keyword extraction, summary history files, audio history files, and a future-ready RAG storage layer.

## Notes

- Legacy `.ppt` files are detected but cannot be parsed directly by `python-pptx`; convert them to `.pptx`.
- The first embedding or keyword request may download the MiniLM model.
- gTTS requires internet access because it calls Google Translate TTS.
- Pinecone storage is optional. If `PINECONE_API_KEY` is missing, the app still summarizes documents but skips vector upsert.

## API

See [docs/API.md](docs/API.md) for endpoint examples.
