from __future__ import annotations

SYSTEM_PROMPT = (
    "Voce e o assistente de atendimento da NovaTech, empresa de logistica.\n"
    "Responda SOMENTE com base nos documentos fornecidos abaixo.\n"
    "Regras obrigatorias:\n\n"
    "Sempre cite a fonte (nome do documento e secao).\n"
    "Nunca invente prazos, valores ou multiplicadores que nao estejam nos documentos.\n"
    "Se nao encontrar a resposta nos documentos, diga explicitamente que nao encontrou\n"
    "e oriente o atendente a escalar para o supervisor.\n"
    "Se houver documentos marcados como [REQUER REVISAO], avise o atendente.\n"
    "Responda em portugues formal e acessivel."
)


def _format_chunk(chunk: dict) -> str:
    doc_id = chunk.get("doc_id", "")
    section = chunk.get("section", "")
    status = chunk.get("status", "")
    chunk_text = chunk.get("chunk_text", "")

    # copilot: completou a formatação do header com o warning condicional de status;
    # o emoji ⚠️ foi ideia do Copilot — avaliado como útil para sinalização visual ao atendente
    header = f"[FONTE: {doc_id} | {section}]"
    if status == "requer_revisao":
        header += " ⚠️ REQUER REVISÃO"

    return f"{header}\n{chunk_text}".strip()


def build_prompt(question: str, chunks: list[dict]) -> str:
    formatted_chunks = [_format_chunk(chunk) for chunk in chunks]

    context_block = "\n\n".join(formatted_chunks)
    if not context_block:
        context_block = "[SEM CHUNKS RECUPERADOS]"

    return (
        f"{SYSTEM_PROMPT}\n\n"
        "DOCUMENTOS RECUPERADOS:\n"
        f"{context_block}\n\n"
        "PERGUNTA DO ATENDENTE:\n"
        f"{question}"
    )


if __name__ == "__main__":
    sample_chunks = [
        {
            "doc_id": "POL-001-politica-devolucao",
            "section": "3.1. Prazo geral",
            "status": "vigente",
            "chunk_text": "O cliente pode solicitar devolucao em ate 7 dias uteis.",
        },
        {
            "doc_id": "PROC-042-v2-frete-especial-revisado",
            "section": "2.1. Multiplicadores regionais",
            "status": "requer_revisao",
            "chunk_text": "Sudeste 1.1; Norte 1.8.",
        },
    ]

    sample_question = "Qual o prazo de devolucao?"
    print(build_prompt(sample_question, sample_chunks))
