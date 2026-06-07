from __future__ import annotations

try:
    from rag.prompt_builder import build_prompt
    from rag.search import search
except ModuleNotFoundError:
    from prompt_builder import build_prompt
    from search import search


TEST_QUESTIONS = [
    "Qual o prazo de devolucao?",
    "Posso devolver carga perigosa?",
    "Qual o SLA do cliente Gold?",
    "Quanto custa o frete para 600kg para Manaus?",
    "Qual o multiplicador de frete para o Sudeste?",
]

EXPECTED_DOC_IDS = {
    "Qual o prazo de devolucao?": {"POL-001-politica-devolucao"},
    "Posso devolver carga perigosa?": {"POL-001-politica-devolucao"},
    "Qual o SLA do cliente Gold?": {"SLA-2024-tabela-sla-clientes"},
    "Quanto custa o frete para 600kg para Manaus?": {"PROC-042-v2-frete-especial-revisado"},
    "Qual o multiplicador de frete para o Sudeste?": {"PROC-042-v2-frete-especial-revisado"},
}


def evaluate(n_results: int = 5) -> None:
    total = len(TEST_QUESTIONS)
    hits = 0

    for index, question in enumerate(TEST_QUESTIONS, start=1):
        print("=" * 100)
        print(f"PERGUNTA {index}: {question}")

        chunks = search(question=question, n_results=n_results)

        print("\nChunks recuperados:")
        if not chunks:
            print("- Nenhum chunk recuperado")
        else:
            for rank, item in enumerate(chunks, start=1):
                print(
                    f"{rank}. {item['doc_id']} | {item['section']} | "
                    f"score={item['similarity_score']:.4f}"
                )

        expected = EXPECTED_DOC_IDS.get(question, set())
        retrieved_doc_ids = {item["doc_id"] for item in chunks}
        matched = sorted(expected.intersection(retrieved_doc_ids))
        status = "✅ CORRETO" if matched else "❌ INCORRETO"
        if matched:
            hits += 1

        print("\nComparacao com gabarito (Anexo B):")
        print(f"- Esperado: {', '.join(sorted(expected)) if expected else 'N/A'}")
        print(
            "- Encontrado no top-N: "
            f"{', '.join(matched) if matched else 'nenhum documento esperado'}"
        )
        print(f"- Resultado: {status}")

        prompt = build_prompt(question=question, chunks=chunks)
        print("\nPrompt montado:")
        print(prompt)
        print()

    accuracy = (hits / total) * 100 if total else 0.0
    print("=" * 100)
    print("RESUMO FINAL")
    print(f"Acertos: {hits}/{total}")
    print(f"Acuracia: {accuracy:.1f}%")


if __name__ == "__main__":
    evaluate(n_results=5)
