"""
Avaliação do pipeline — NovaTech RAG
Testa 5 perguntas do mapa de cobertura do Anexo B,
compara chunks recuperados com o gabarito e documenta problemas.

Gerado com auxílio do GitHub Copilot.
"""

from search import search
from prompt_builder import build_and_report

# === Gabarito do Anexo B ===
# Mapeamento: pergunta → chunks que DEVEM ser recuperados (doc_id esperado)
GABARITO = [
    {
        "id": 1,
        "pergunta": "Qual o prazo de devolução?",
        "chunks_esperados": ["POL-001"],
        "chunks_secundarios": ["POL-001"],
        "observacao": "Deve recuperar seção 3.1 (prazo geral) e seção 3.2 (exceções)",
    },
    {
        "id": 2,
        "pergunta": "Posso devolver carga perigosa?",
        "chunks_esperados": ["POL-001"],
        "chunks_secundarios": ["FAQ-Atendimento"],
        "observacao": "Resposta correta: NÃO é elegível. Chunk POL-001 seção 3.2 é mandatório.",
    },
    {
        "id": 3,
        "pergunta": "Qual o SLA do cliente Gold?",
        "chunks_esperados": ["SLA-2024"],
        "chunks_secundarios": ["SLA-2024"],
        "observacao": "Deve retornar SLA-2024 com dados de chamados gerais e incidentes críticos",
    },
    {
        "id": 4,
        "pergunta": "Quanto custa o frete para 600kg para Manaus?",
        "chunks_esperados": ["PROC-042-v2"],
        "chunks_secundarios": ["PROC-042-v1"],
        "observacao": "Risco: PROC-042-v1 pode aparecer junto com v2 causando conflito de multiplicadores (Norte: 1.6 vs 1.8)",
    },
    {
        "id": 5,
        "pergunta": "Qual o multiplicador de frete para o Sudeste?",
        "chunks_esperados": ["PROC-042-v2"],
        "chunks_secundarios": ["PROC-042-v1"],
        "observacao": "Contradição: v1=1.0, v2=1.1. Ambas podem ser recuperadas.",
    },
]


def evaluate_retrieval():
    """
    Executa os 5 testes de retrieval, compara com gabarito e imprime relatório.
    """
    print("=" * 70)
    print("AVALIAÇÃO DO PIPELINE DE RETRIEVAL — NovaTech RAG")
    print("=" * 70)

    resultados = []

    for caso in GABARITO:
        print(f"\n{'─'*70}")
        print(f"TESTE {caso['id']}: {caso['pergunta']}")
        print(f"Observação: {caso['observacao']}")
        print()

        # Busca os 5 chunks mais similares
        chunks = search(caso["pergunta"], n_results=5)

        # Verifica se os chunks esperados foram recuperados
        recuperados_ids = [c["metadata"]["doc_id"] for c in chunks]

        esperados_encontrados = []
        esperados_ausentes = []
        for esperado in caso["chunks_esperados"]:
            # Checa se algum chunk recuperado é do documento esperado
            if any(esperado in rid for rid in recuperados_ids):
                esperados_encontrados.append(esperado)
            else:
                esperados_ausentes.append(esperado)

        # Detecta conflito de versões
        tem_conflito = (
            any("PROC-042-v1" in rid for rid in recuperados_ids)
            and any("PROC-042-v2" in rid for rid in recuperados_ids)
        )

        # Imprime chunks recuperados
        print("Chunks recuperados:")
        for i, chunk in enumerate(chunks, 1):
            meta = chunk["metadata"]
            status_flag = " ⚠️" if meta["doc_status"] == "requer_revisao" else ""
            print(
                f"  [{i}] {meta['doc_id']}{status_flag} | "
                f"Sim: {chunk['similarity']:.3f} | "
                f"Seção: {meta['section'][:50]}"
            )

        # Avaliação
        acerto = len(esperados_encontrados) == len(caso["chunks_esperados"])

        print(f"\nResultado:")
        print(f"  Esperados encontrados: {esperados_encontrados or '—'}")
        print(f"  Esperados ausentes:    {esperados_ausentes or '—'}")
        print(f"  Conflito de versões:   {'⚠️  SIM' if tem_conflito else 'Não'}")
        print(f"  Status:                {'✅ CORRETO' if acerto else '❌ INCORRETO/PARCIAL'}")

        resultados.append({
            "id": caso["id"],
            "pergunta": caso["pergunta"],
            "acerto": acerto,
            "conflito_versoes": tem_conflito,
            "chunks": chunks,
        })

        # Monta e exibe estatísticas do prompt
        build_and_report(caso["pergunta"], chunks)

    # Resumo
    print(f"\n{'='*70}")
    print("RESUMO DOS TESTES")
    print(f"{'='*70}")
    acertos = sum(1 for r in resultados if r["acerto"])
    conflitos = sum(1 for r in resultados if r["conflito_versoes"])
    print(f"Testes corretos:        {acertos}/{len(GABARITO)}")
    print(f"Conflitos de versão:    {conflitos} teste(s)")

    return resultados


if __name__ == "__main__":
    evaluate_retrieval()
