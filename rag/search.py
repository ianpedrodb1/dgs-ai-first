"""
Módulo de busca semântica — NovaTech RAG
Recebe uma pergunta, gera embedding, busca os N chunks mais similares
no ChromaDB e retorna com score de similaridade.

Gerado com auxílio do GitHub Copilot.
"""

import chromadb
from sentence_transformers import SentenceTransformer

CHROMA_DIR = __file__.replace("search.py", "").rstrip("/") + "/../chroma_db"
COLLECTION_NAME = "novatech_docs"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

_model = None
_collection = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def _get_collection():
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        _collection = client.get_collection(COLLECTION_NAME)
    return _collection


def search(question: str, n_results: int = 5) -> list[dict]:
    """
    Busca os N chunks mais similares à pergunta.

    Retorna lista de dicts com:
        - content: texto do chunk
        - metadata: metadados do chunk
        - score: distância cosseno (0 = idêntico, 2 = oposto)
        - similarity: 1 - (distance / 2), em [0, 1] para leitura humana
    """
    model = _get_model()
    collection = _get_collection()

    # Gera embedding da pergunta
    # Copilot completion: encode retorna numpy array, converter para lista
    query_embedding = model.encode([question])[0].tolist()

    # Busca no ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    # Formata resultado
    # Copilot sugeriu zip para combinar os resultados paralelos
    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        # Converte distância cosseno para similaridade legível [0, 1]
        similarity = round(1 - (dist / 2), 4)
        chunks.append({
            "content": doc,
            "metadata": meta,
            "distance": round(dist, 4),
            "similarity": similarity,
        })

    return chunks


def search_and_print(question: str, n_results: int = 5):
    """Helper para debug: busca e imprime resultados formatados."""
    print(f"\n{'='*60}")
    print(f"PERGUNTA: {question}")
    print(f"{'='*60}")

    chunks = search(question, n_results)
    for i, chunk in enumerate(chunks, 1):
        meta = chunk["metadata"]
        print(f"\n[{i}] {meta['doc_id']} — {meta['section']}")
        print(f"    Similaridade: {chunk['similarity']} | Status: {meta['doc_status']}")
        print(f"    Tem tabela: {'Sim' if meta.get('has_table') else 'Não'}")
        print(f"    Trecho: {chunk['content'][:200].strip()}...")

    return chunks


if __name__ == "__main__":
    search_and_print("Qual o prazo de devolução para carga perigosa?")
