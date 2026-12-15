"""One-off: embed data/knowledge_base/*.md and load it into Qdrant.

Usage (from the repo root, with QDRANT_URL / QDRANT_API_KEY set in .env):
    python scripts/seed_qdrant.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from qdrant_client.models import Distance, PointStruct, VectorParams  # noqa: E402

from backend.app.services.retriever import COLLECTION_NAME, _qdrant, embed  # noqa: E402
from backend.app.services.text_chunker import chunk_text  # noqa: E402

DATA_DIR = ROOT / "data" / "knowledge_base"


def main():
    client = _qdrant()
    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)  # re-seeding is idempotent
    client.create_collection(
        COLLECTION_NAME, vectors_config=VectorParams(size=384, distance=Distance.COSINE)
    )
    points, pid = [], 0
    for file in sorted(DATA_DIR.glob("*.md")):
        for i, chunk in enumerate(chunk_text(file.read_text(encoding="utf-8"))):
            points.append(
                PointStruct(id=pid, vector=embed(chunk),
                            payload={"filename": file.name, "chunk_id": i, "text": chunk})
            )
            pid += 1
    client.upsert(COLLECTION_NAME, points=points)
    print(f"Inserted {len(points)} chunks from {len(list(DATA_DIR.glob('*.md')))} files")


if __name__ == "__main__":
    main()
