from __future__ import annotations

import chromadb
from sentence_transformers import SentenceTransformer


CHROMA_DIR = "chroma_db"
COLLECTION_NAME = "novatech_docs"
MODEL_NAME = "all-MiniLM-L6-v2"
_MODEL: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _MODEL
    if _MODEL is None:
        _MODEL = SentenceTransformer(MODEL_NAME)
    return _MODEL


def search(question: str, n_results: int = 5) -> list[dict]:
    if not question or not question.strip():
        return []

    model = _get_model()
    query_embedding = model.encode(question, normalize_embeddings=True).tolist()

    client = chromadb.PersistentClient(path=CHROMA_DIR)
    collection = client.get_collection(name=COLLECTION_NAME)

    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    # copilot: sugeriu a conversão de embedding numpy → .tolist() e a estrutura do zip
    # para iterar documentos, metadatas e distances em paralelo; avaliado e mantido
    output: list[dict] = []
    for chunk_text, metadata, distance in zip(documents, metadatas, distances):
        similarity_score = 1.0 - float(distance)
        output.append(
            {
                "chunk_text": chunk_text,
                "doc_id": metadata.get("doc_id", ""),
                "section": metadata.get("section", ""),
                "status": metadata.get("status", ""),
                "similarity_score": similarity_score,
            }
        )

    output.sort(key=lambda item: item["similarity_score"], reverse=True)
    return output


if __name__ == "__main__":
    sample_question = "Qual o prazo de devolucao?"
    results = search(sample_question, n_results=5)

    print(f"Pergunta: {sample_question}")
    for idx, item in enumerate(results, start=1):
        print(
            f"{idx}. doc={item['doc_id']} | secao={item['section']} | "
            f"status={item['status']} | score={item['similarity_score']:.4f}"
        )
