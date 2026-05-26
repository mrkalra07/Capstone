from pinecone import Pinecone, ServerlessSpec

from utils.config import settings

INDEX_DIMENSION = 384


def upsert_chunks(document_id: str, chunks: list[dict], embeddings: list[list[float]]) -> None:
    if not settings.vector_storage_enabled or not settings.pinecone_api_key:
        return

    try:
        pc = Pinecone(api_key=settings.pinecone_api_key)
        index_list = pc.list_indexes()
        existing_indexes = set(index_list.names()) if hasattr(index_list, "names") else {index["name"] for index in index_list}
        if settings.pinecone_index not in existing_indexes:
            pc.create_index(
                name=settings.pinecone_index,
                dimension=INDEX_DIMENSION,
                metric="cosine",
                spec=ServerlessSpec(cloud=settings.pinecone_cloud, region=settings.pinecone_region),
            )

        index = pc.Index(settings.pinecone_index)
        vectors = [
            {
                "id": f"{document_id}-{chunk['id']}",
                "values": vector,
                "metadata": {
                    "document_id": document_id,
                    "text": chunk["text"][:3000],
                    **chunk.get("metadata", {}),
                },
            }
            for chunk, vector in zip(chunks, embeddings, strict=False)
        ]
        if vectors:
            index.upsert(vectors=vectors, namespace=document_id)
    except Exception as exc:
        print(f"Pinecone vector storage skipped: {exc}")
