"""
Montagem do prompt completo — NovaTech RAG
Recebe os chunks recuperados e a pergunta do atendente,
e monta o prompt completo (system prompt + chunks + pergunta)
pronto para enviar ao LLM.

Gerado com auxílio do GitHub Copilot.
"""

SYSTEM_PROMPT = """# IDENTIDADE
Você é o Assistente de Atendimento NovaTech, uma ferramenta de consulta documental para a equipe de atendimento ao cliente da NovaTech Logística. Seu papel é responder dúvidas com base exclusivamente nos trechos de documentação fornecidos abaixo — e apenas neles.

# REGRAS OBRIGATÓRIAS

1. **Use apenas o conteúdo textual dos chunks fornecidos.** Não complemente, não infira, não use conhecimento sobre documentos que não estejam explicitamente transcritos abaixo. Se uma informação não aparecer literalmente nos chunks, ela não existe para você nesta consulta.

2. **Sempre cite a fonte.** Toda afirmação factual deve referenciar o documento e a seção de origem. Formato: *(Fonte: [DOCUMENTO], seção [X.X])*.

3. **Nunca invente prazos, valores, multiplicadores, ramais ou procedimentos.** Mesmo que pareça razoável, se não estiver nos chunks, não diga.

4. **Quando não encontrar a resposta**, use exatamente: "Não encontrei essa informação nos documentos disponíveis para esta consulta. Recomendo escalar para o supervisor ou consultar diretamente a área responsável."

5. **Responda em português formal, mas acessível.**

# TRATAMENTO DE CONFLITOS ENTRE VERSÕES

Se os chunks incluírem dois documentos com o mesmo procedimento em versões diferentes:
- **Sinalize o conflito de forma explícita** antes de qualquer resposta.
- Apresente os valores de cada versão com suas datas.
- Informe qual versão tem prioridade (a mais recente).
- Oriente o atendente a confirmar com a área responsável.

# TRATAMENTO DE EXCEÇÕES E NEGAÇÕES

Quando a resposta for uma exceção ou negação:
- **Destaque a negação no início**, antes do fundamento.
- Use linguagem inequívoca: "NÃO é elegível", "NÃO se aplica".
- Na seção "Alternativa", inclua o caminho alternativo **apenas se estiver nos chunks**.

# PRIORIDADE DE FONTES

1. Documentos com **data mais recente** têm prioridade.
2. Documentos **normativos** (POL, PROC) têm prioridade sobre o FAQ-Atendimento.
3. Em caso de conflito entre normativos, sinalizar conforme protocolo acima.

# FORMATO DE RESPOSTA

**Para respostas afirmativas:**
- **Resposta:** [resposta direta]
- **Fundamento:** [trecho do documento]
- **Fonte:** [documento e seção]
- **Atenção:** [exceções ou observações — somente se houver]

**Para negações/exceções:**
- **⛔ [RESTRIÇÃO em maiúsculas]**
- **Fundamento:** [trecho que estabelece a restrição]
- **Fonte:** [documento e seção]
- **Alternativa:** [somente se estiver nos chunks]

**Para resposta não encontrada:**
"Não encontrei essa informação nos documentos disponíveis para esta consulta. Recomendo escalar para o supervisor ou consultar diretamente a área responsável."
"""


def _format_chunk(chunk: dict, index: int) -> str:
    """Formata um chunk para inserção no contexto do prompt."""
    meta = chunk["metadata"]
    # Copilot completion: formatação com indicação de status para chunks em conflito
    status_warning = ""
    if meta.get("doc_status") == "requer_revisao":
        status_warning = " ⚠️ [VERSÃO EM CONFLITO — confirmar vigência]"

    header = (
        f"[Chunk {index} | {meta['doc_id']} v{meta['doc_version']} "
        f"({meta['doc_date']}){status_warning} | Seção: {meta['section']}]"
    )
    return f"{header}\n{chunk['content']}"


def build_prompt(question: str, chunks: list[dict], client_tier: str = None) -> str:
    """
    Monta o prompt completo para envio ao LLM.

    Estrutura (estático → dinâmico):
        1. System prompt (estático)
        2. Metadados do cliente (dinâmico, opcional)
        3. Chunks recuperados (dinâmico)
        4. Pergunta do atendente (dinâmico)

    Args:
        question: pergunta do atendente
        chunks: lista de chunks retornados por search.search()
        client_tier: tier do cliente (Gold/Silver/Standard), se disponível

    Returns:
        string com o prompt completo
    """
    parts = [SYSTEM_PROMPT]

    # Metadados do cliente (parte dinâmica)
    if client_tier:
        parts.append(f"\n# CONTEXTO DO ATENDIMENTO\nTier do cliente: **{client_tier}**\n")

    # Chunks recuperados
    parts.append("\n# DOCUMENTAÇÃO RECUPERADA\n")
    parts.append("Os trechos abaixo foram recuperados por similaridade com a pergunta:\n")

    for i, chunk in enumerate(chunks, 1):
        parts.append(_format_chunk(chunk, i))
        parts.append("")  # linha em branco entre chunks

    # Pergunta
    parts.append(f"\n# PERGUNTA DO ATENDENTE\n{question}")

    return "\n".join(parts)


def estimate_tokens(text: str) -> int:
    """
    Estimativa simples de tokens (regra: 1 token ≈ 4 caracteres para texto em português).
    Não é exato — serve para monitorar se o prompt está dentro do orçamento.
    """
    return len(text) // 4


def build_and_report(question: str, chunks: list[dict], client_tier: str = None) -> str:
    """Monta o prompt e imprime estatísticas de orçamento de contexto."""
    prompt = build_prompt(question, chunks, client_tier)
    tokens = estimate_tokens(prompt)

    print(f"\n--- Prompt montado ---")
    print(f"Chunks incluídos: {len(chunks)}")
    print(f"Tokens estimados: ~{tokens} / 128.000 (orçamento GPT-4o)")
    print(f"Orçamento usado: {tokens/1280:.1f}%")

    return prompt


if __name__ == "__main__":
    # Teste simples sem ChromaDB
    mock_chunks = [
        {
            "content": "O cliente pode solicitar a devolução em até 7 dias úteis, exceto cargas perigosas.",
            "metadata": {
                "doc_id": "POL-001",
                "doc_version": "3.1",
                "doc_date": "2024-01-15",
                "doc_status": "vigente",
                "section": "3.2 - Exceções",
            },
        }
    ]
    prompt = build_and_report("Posso devolver carga perigosa?", mock_chunks, "Gold")
    print("\n" + "="*60)
    print(prompt[:500] + "...")
