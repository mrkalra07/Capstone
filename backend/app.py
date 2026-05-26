from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routes.audio import router as audio_router
from routes.health import router as health_router
from routes.summarize import router as summarize_router
from routes.upload import router as upload_router
from utils.config import settings
from utils.storage import ensure_storage


ensure_storage()

app = FastAPI(
    title="AI Document Summarization and Voice Generation API",
    description="Upload documents, summarize with Groq, store embeddings in Pinecone, and generate narration audio.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/outputs", StaticFiles(directory=settings.outputs_dir), name="outputs")

app.include_router(health_router)
app.include_router(upload_router)
app.include_router(summarize_router)
app.include_router(audio_router)
