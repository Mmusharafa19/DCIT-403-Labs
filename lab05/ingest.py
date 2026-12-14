"""Lab 5, Steps 1 and 2: load the clinic documents, split them into chunks, embed and store them in Chroma.

    python lab05/ingest.py                          # 500-character chunks, 100 overlap (default)
    python lab05/ingest.py --size 250 --overlap 50  # tuning task (evidence/chunking.md)

Chroma's default embedding model (all-MiniLM-L6-v2) runs locally, so no key is needed. It downloads
a small model the first time. The store lives in lab05/db/, which is git-ignored: rebuild it with
this script.
"""
import argparse
import sys
from pathlib import Path

import chromadb

sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console safety
HERE = Path(__file__).resolve().parent
DOCS = HERE / "docs"
DB = HERE / "db"
COLLECTION = "clinic"


def load_docs(folder: Path = DOCS) -> list[dict]:
    """Step 1 (load): read every .md and .txt file in docs/."""
    files = sorted(p for p in folder.iterdir() if p.suffix in (".md", ".txt"))
    return [{"source": p.name, "text": p.read_text(encoding="utf-8")} for p in files]


def split(text: str, size: int = 500, overlap: int = 100) -> list[str]:
    """Step 1 (split): cut text into chunks of `size` characters; each chunk repeats the last
    `overlap` characters of the one before, so a sentence cut at a boundary appears whole in
    at least one chunk (as long as it is shorter than the overlap)."""
    if not 0 <= overlap < size:
        raise ValueError("overlap must be at least 0 and smaller than size")
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks


def chunk_docs(docs: list[dict], size: int, overlap: int) -> list[dict]:
    """Split every document, keeping the source file name with each chunk."""
    return [{"source": d["source"], "text": c} for d in docs for c in split(d["text"], size, overlap)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=500)
    ap.add_argument("--overlap", type=int, default=100)
    args = ap.parse_args()

    docs = load_docs()
    chunks = chunk_docs(docs, args.size, args.overlap)
    print(f"Chunk size {args.size}, overlap {args.overlap}")
    for d in docs:
        n = sum(1 for c in chunks if c["source"] == d["source"])
        print(f"  {d['source']:<28} {len(d['text']):>5} chars -> {n} chunks")

    # Step 2 (embed and store). Start from an empty collection so chunks from an earlier
    # chunk size do not stay behind (belief revision: replace, then re-ingest).
    client = chromadb.PersistentClient(path=str(DB))
    if COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)
    col = client.get_or_create_collection(COLLECTION, metadata={"size": args.size, "overlap": args.overlap})
    col.upsert(
        ids=[f"{c['source']}-{i}" for i, c in enumerate(chunks)],
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"]} for c in chunks],
    )
    print(col.count(), "chunks stored")


if __name__ == "__main__":
    main()
