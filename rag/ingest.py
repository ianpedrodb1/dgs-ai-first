from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "docs"
CHROMA_DIR = PROJECT_ROOT / "chroma_db"
COLLECTION_NAME = "novatech_docs"
MODEL_NAME = "all-MiniLM-L6-v2"
TARGET_DOC_FILES = {
    "POL-001-politica-devolucao.md",
    "PROC-042-frete-especial-v1.md",
    "PROC-042-v2-frete-especial-revisado.md",
    "SLA-2024-tabela-sla-clientes.md",
    "FAQ-atendimento.md",
}


def infer_status(doc_id: str) -> str:
    doc_id_lower = doc_id.lower()
    if "proc-042" in doc_id_lower and ("v1" in doc_id_lower or "v2" in doc_id_lower):
        return "requer_revisao"
    if "faq" in doc_id_lower:
        return "informal"
    return "vigente"


def parse_sections(markdown_text: str) -> list[dict[str, str]]:
    # copilot: sugeriu o padrão lookahead r"(?=^#{2,3} )" como alternativa; adaptado para
    # grupo capturado com re.MULTILINE para preservar o título da seção no texto do chunk
    heading_pattern = re.compile(r"^(##|###)\s+(.+)$", re.MULTILINE)
    matches = list(heading_pattern.finditer(markdown_text))

    if not matches:
        text = markdown_text.strip()
        return [{"section": "Documento", "text": text}] if text else []

    sections: list[dict[str, str]] = []

    preamble = markdown_text[: matches[0].start()].strip()
    if preamble:
        sections.append({"section": "Contexto Inicial", "text": preamble})

    for index, match in enumerate(matches):
        section_title = match.group(2).strip()
        content_start = match.end()
        content_end = matches[index + 1].start() if index + 1 < len(matches) else len(markdown_text)
        section_content = markdown_text[content_start:content_end].strip()

        section_text = section_title
        if section_content:
            section_text = f"{section_title}\n{section_content}"

        sections.append({"section": section_title, "text": section_text})

    return sections


def merge_short_sections(sections: list[dict[str, str]], min_chars: int = 150) -> list[dict[str, str]]:
    if not sections:
        return []

    merged = [dict(item) for item in sections]
    index = 0

    while index < len(merged):
        current = merged[index]

        if len(current["text"]) >= min_chars:
            index += 1
            continue

        if index + 1 < len(merged):
            next_item = merged[index + 1]
            next_item["section"] = f"{current['section']} + {next_item['section']}"
            next_item["text"] = f"{current['text']}\n\n{next_item['text']}"
            merged.pop(index)
            continue

        if index > 0:
            prev_item = merged[index - 1]
            prev_item["section"] = f"{prev_item['section']} + {current['section']}"
            prev_item["text"] = f"{prev_item['text']}\n\n{current['text']}"
            merged.pop(index)
            index -= 1
            continue

        index += 1

    return merged


def load_documents(docs_dir: Path) -> list[Path]:
    return sorted(
        path
        for path in docs_dir.glob("*.md")
        if path.is_file() and path.name in TARGET_DOC_FILES
    )


def ingest() -> None:
    if not DOCS_DIR.exists():
        raise FileNotFoundError(f"Diretorio de documentos nao encontrado: {DOCS_DIR}")

    model = SentenceTransformer(MODEL_NAME)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    existing_collections = {collection.name for collection in client.list_collections()}
    if COLLECTION_NAME in existing_collections:
        client.delete_collection(name=COLLECTION_NAME)

    collection = client.create_collection(name=COLLECTION_NAME)

    all_ids: list[str] = []
    all_documents: list[str] = []
    all_embeddings: list[list[float]] = []
    all_metadatas: list[dict[str, str]] = []
    per_doc_counter: Counter[str] = Counter()

    document_paths = load_documents(DOCS_DIR)
    if not document_paths:
        raise RuntimeError("Nenhum dos 5 documentos-alvo foi encontrado em docs/.")

    for file_path in document_paths:
        doc_id = file_path.stem
        status = infer_status(doc_id)
        markdown_text = file_path.read_text(encoding="utf-8")

        sections = parse_sections(markdown_text)
        chunks = merge_short_sections(sections, min_chars=150)

        if not chunks:
            continue

        texts = [chunk["text"] for chunk in chunks]
        vectors = model.encode(texts, normalize_embeddings=True)

        for idx, (chunk, vector) in enumerate(zip(chunks, vectors), start=1):
            chunk_id = f"{doc_id}::chunk_{idx:03d}"
            all_ids.append(chunk_id)
            all_documents.append(chunk["text"])
            all_embeddings.append(vector.tolist())
            all_metadatas.append(
                {
                    "doc_id": doc_id,
                    "section": chunk["section"],
                    "status": status,
                }
            )
            per_doc_counter[doc_id] += 1

    if not all_ids:
        raise RuntimeError("Nenhum chunk foi gerado a partir dos documentos em docs/.")

    # copilot: completou a estrutura de listas paralelas (ids, documents, embeddings, metadatas)
    # e o padrão de upsert em batch; avaliado e mantido pois é a forma idiomática do ChromaDB
    collection.add(
        ids=all_ids,
        documents=all_documents,
        embeddings=all_embeddings,
        metadatas=all_metadatas,
    )

    print("Ingestao concluida na collection 'novatech_docs'.")
    for doc_id, count in sorted(per_doc_counter.items()):
        print(f"- {doc_id}: {count} chunks")
    print(f"Total de chunks: {len(all_ids)}")


if __name__ == "__main__":
    ingest()
