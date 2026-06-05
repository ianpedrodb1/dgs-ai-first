"""
Pipeline de ingestão — NovaTech RAG
Lê os documentos .md da pasta docs/, divide em chunks por seção,
gera embeddings com sentence-transformers e armazena no ChromaDB.

Estratégia de chunking: hierárquica por seção (headings ##/###)
Justificativa: preserva unidade semântica dos procedimentos e tabelas,
evitando cortar regras/exceções no meio (ex: POL-001 seção 3.2 é uma
unidade completa — se cortada por tokens fixos, a exceção de carga
perigosa pode ficar em chunk separado da regra geral).

Gerado com auxílio do GitHub Copilot (completions nas funções de
chunking e extração de metadados).
"""

import os
import re
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

# === Configuração ===
DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "docs")
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "chroma_db")
COLLECTION_NAME = "novatech_docs"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Mapeamento de arquivo → metadados do documento
DOC_METADATA = {
    "POL-001-politica-devolucao.md": {
        "doc_id": "POL-001",
        "doc_title": "Política de Devolução de Mercadorias",
        "doc_version": "3.1",
        "doc_date": "2024-01-15",
        "doc_status": "vigente",
        "doc_type": "normativo",
    },
    "PROC-042-frete-especial-v1.md": {
        "doc_id": "PROC-042-v1",
        "doc_title": "Procedimento de Cálculo de Frete Especial",
        "doc_version": "1.0",
        "doc_date": "2023-03-03",
        "doc_status": "requer_revisao",  # coexiste com v2 sem hierarquia clara
        "doc_type": "normativo",
    },
    "PROC-042-v2-frete-especial-revisado.md": {
        "doc_id": "PROC-042-v2",
        "doc_title": "Procedimento de Cálculo de Frete Especial (Revisado)",
        "doc_version": "2.0",
        "doc_date": "2023-11-10",
        "doc_status": "requer_revisao",  # coexiste com v1 sem hierarquia clara
        "doc_type": "normativo",
    },
    "SLA-2024-tabela-sla-clientes.md": {
        "doc_id": "SLA-2024",
        "doc_title": "Tabela de SLA por Tipo de Cliente",
        "doc_version": "2024.1",
        "doc_date": "2024-01-02",
        "doc_status": "vigente",
        "doc_type": "normativo",
    },
    "FAQ-atendimento.md": {
        "doc_id": "FAQ-Atendimento",
        "doc_title": "Perguntas Frequentes do Time de Suporte",
        "doc_version": "nao_controlada",
        "doc_date": "2024-01-01",  # aproximado
        "doc_status": "informal",
        "doc_type": "faq",
    },
}

# Arquivos a ignorar (materiais do curso, não documentos da NovaTech)
IGNORE_FILES = {
    "anexo-a-documentacao-simulada-novatech.md",
    "anexo-b-chunks-referencia-rag.md",
    "exercicio-fase-1-entendimento.md",
}


def load_document(filepath: str) -> str:
    """Lê o conteúdo de um arquivo markdown."""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def chunk_by_section(content: str, doc_meta: dict) -> list[dict]:
    """
    Divide o documento em chunks por seção (headings ## e ###).
    Cada chunk inclui o título da seção pai para preservar contexto.

    Estratégia escolhida (Copilot sugeriu split por regex, adaptado):
    - Divide em heading ## ou ###
    - Mantém o heading como parte do chunk
    - Seções < 100 chars são fundidas com a próxima
    - Tabelas são mantidas inteiras no chunk da seção
    """
    # Divide nos headings de nível 2 e 3
    # Copilot completion: padrão regex para capturar heading + conteúdo
    pattern = r"(?=^#{2,3} )"
    raw_sections = re.split(pattern, content, flags=re.MULTILINE)

    chunks = []
    buffer = ""
    buffer_heading = ""

    for section in raw_sections:
        section = section.strip()
        if not section:
            continue

        # Extrai o heading da seção
        heading_match = re.match(r"^(#{2,3}) (.+)", section)
        heading = heading_match.group(2) if heading_match else "Sem título"

        # Seções muito curtas: fundir com próxima (evita chunks de 1 linha)
        if len(section) < 150 and buffer:
            buffer += "\n\n" + section
            continue

        # Se há buffer acumulado, salva como chunk
        if buffer:
            chunks.append(_make_chunk(buffer, buffer_heading, doc_meta, len(chunks)))

        buffer = section
        buffer_heading = heading

    # Salva o último buffer
    if buffer:
        chunks.append(_make_chunk(buffer, buffer_heading, doc_meta, len(chunks)))

    return chunks


def _make_chunk(content: str, section: str, doc_meta: dict, index: int) -> dict:
    """Monta o dicionário de chunk com metadados completos."""
    chunk_id = f"{doc_meta['doc_id']}__chunk_{index:03d}"
    return {
        "id": chunk_id,
        "content": content,
        "metadata": {
            **doc_meta,
            "section": section,
            "chunk_index": index,
            "has_table": "|" in content,  # heurística simples para detectar tabelas
        },
    }


def ingest_documents():
    """Pipeline principal de ingestão."""
    print("=== Iniciando ingestão ===\n")

    # Inicializa o modelo de embeddings
    # Copilot sugeriu o bloco de inicialização com print de progresso
    print(f"Carregando modelo de embeddings: {EMBEDDING_MODEL}")
    model = SentenceTransformer(EMBEDDING_MODEL)
    print("Modelo carregado.\n")

    # Inicializa o ChromaDB
    client = chromadb.PersistentClient(path=CHROMA_DIR)

    # Recria a collection (permite re-ingestão limpa)
    try:
        client.delete_collection(COLLECTION_NAME)
        print(f"Collection '{COLLECTION_NAME}' existente removida.")
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},  # distância cosseno para embeddings de texto
    )
    print(f"Collection '{COLLECTION_NAME}' criada.\n")

    # Processa cada documento
    total_chunks = 0
    for filename, doc_meta in DOC_METADATA.items():
        if filename in IGNORE_FILES:
            continue

        filepath = os.path.join(DOCS_DIR, filename)
        if not os.path.exists(filepath):
            print(f"⚠️  Arquivo não encontrado: {filename}")
            continue

        print(f"Processando: {filename}")
        content = load_document(filepath)
        chunks = chunk_by_section(content, doc_meta)
        print(f"  → {len(chunks)} chunks gerados")

        if not chunks:
            continue

        # Gera embeddings para todos os chunks do documento de uma vez (mais eficiente)
        texts = [c["content"] for c in chunks]
        embeddings = model.encode(texts, show_progress_bar=False).tolist()

        # Insere no ChromaDB
        # Copilot completion: estrutura do upsert com listas paralelas
        collection.upsert(
            ids=[c["id"] for c in chunks],
            documents=texts,
            embeddings=embeddings,
            metadatas=[c["metadata"] for c in chunks],
        )

        total_chunks += len(chunks)
        print(f"  → Inseridos no ChromaDB com sucesso.\n")

    print(f"=== Ingestão concluída: {total_chunks} chunks no total ===")
    return total_chunks


if __name__ == "__main__":
    ingest_documents()
