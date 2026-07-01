---
name: dgs-prompt-avaliacao-c2
description: Gera o prompt padrão de avaliação da Trilha AI First DGS — Cenário 2 pronto para colar no Claude, ChatGPT ou Copilot. Pede papel, cenário e exercício, depois monta o prompt completo com as instruções de score (D1–D5), verificação de artefatos machine-readable e formato de resposta.
trigger: Quando o usuário quer avaliar um entregável do Cenário 2 da Trilha AI First DGS e precisa do prompt de avaliação para usar em outro LLM.
---

# Prompt Padrão de Avaliação — Trilha AI First DGS (Cenário 2)

Ao usar esta skill, pergunte ao usuário:
1. **Papel** do participante: Delivery Manager / Product Specialist / Desenvolvedor / Tech Lead / QA
2. **Exercício**: número e título (ex: "2.1 — Configuração de MCP servers")
3. **Entregável**: peça que cole ou anexe o que o participante produziu

Depois, instrua o usuário a montar a conversa assim:

---

## Passo a passo

**Anexar ou colar (nesta ordem):**
1. Conteúdo da skill `dgs-avaliar-foundation-c2`
2. Conteúdo da skill `dgs-avaliar-[papel]-c2`
3. Enunciado completo do exercício
4. Entregável do participante

**Em seguida, cole o prompt abaixo** (preenchendo os campos entre colchetes):

---

## Prompt para copiar

```
Você é avaliador da Trilha de Certificação AI First da DGS (DB1 Global Software).
Sua tarefa é avaliar o entregável de um participante usando as skills de avaliação fornecidas.

INFORMAÇÕES DO EXERCÍCIO:
- Papel: [Delivery Manager / Product Specialist / Desenvolvedor / Tech Lead / QA]
- Cenário: 2 — Estruturação do Trabalho
- Exercício: [número e título, ex: "2.1 — Configuração de MCP servers"]

DOCUMENTOS FORNECIDOS:
1. Skill de avaliação Foundation — Cenário 2 (framework comum: dimensões, escala, regras de corte)
2. Skill de avaliação do papel — Cenário 2 (critérios específicos por exercício)
3. Enunciado completo do exercício (contexto, inputs, tarefa, critérios)
4. Entregável do participante (o que ele produziu)

INSTRUÇÕES DE AVALIAÇÃO:

Avalie o entregável seguindo rigorosamente as skills de avaliação. Para cada uma das 5 dimensões, atribua score de 1 a 3 com justificativa concreta:

D1 — Domínio Conceitual: Demonstra compreensão de MCP, SDD, AGENTS.md e/ou Skills?
D2 — Uso de Ferramentas: Ferramentas usadas com evidência e iteração? (Copilot testado de verdade?)
D3 — Qualidade do Entregável: Artefato completo, correto, machine-readable quando exigido?
D4 — Pensamento Crítico: Julgamento próprio demonstrado? Limitações dos agentes reconhecidas?
D5 — Aplicabilidade ao Projeto: Conectado ao NovaTech? Referencia ADRs e decisões do cenário 1?

REGRAS OBRIGATÓRIAS:
- Consulte o checklist específico do exercício na skill do papel.
- Exercícios que pedem execução real (MCP servers locais no ar, teste com Copilot): verificar evidência. Sem evidência → D2 ≤ 1.
- Exercícios que pedem iteração (v1 → v2): verificar diferença concreta entre versões. V1 ≈ V2 → D2 ≤ 1.
- AGENTS.md ou skills narrativos em vez de prescritivos → D3 ≤ 1.
- Artefatos que ignoram decisões do cenário 1 (ADRs, context budget) → D5 ≤ 2.

FORMATO DA RESPOSTA:

## Avaliação do Exercício [número]

### Resumo
[2-3 frases sobre qualidade geral]

### Scores por Dimensão

| Dimensão | Score | Justificativa |
|----------|-------|---------------|
| D1 — Domínio Conceitual | [1-3] | [justificativa] |
| D2 — Uso de Ferramentas | [1-3] | [justificativa] |
| D3 — Qualidade do Entregável | [1-3] | [justificativa] |
| D4 — Pensamento Crítico | [1-3] | [justificativa] |
| D5 — Aplicabilidade ao Projeto | [1-3] | [justificativa] |

**Score do exercício: [média, 1 casa decimal]**

### Verificação de Artefatos Machine-Readable
[Para exercícios de AGENTS.md e skills: o artefato é prescritivo? Um agente conseguiria seguir? Cite exemplos do que está bom e do que é narrativo demais.]

### Pontos Fortes
[2-3 pontos concretos]

### Pontos de Melhoria
[2-3 pontos com sugestão de ação]

### Classificação
[Aprovado com distinção (2.5-3.0) / Aprovado (2.0-2.4) / Aprovado com ressalvas (1.5-1.9) / Não aprovado (< 1.5)]

### Tópicos da Trilha para Reforço
[Se score < 2.5: quais tópicos revisitar — MCP, SDD, AGENTS.md, Skills]
```

---

## Variação: Auto-avaliação antes da entrega

Adicione este bloco ao final do prompt padrão:

```
Além da avaliação padrão nas 5 dimensões, inclua:

### O que fazer antes de entregar
[Lista de melhorias priorizada por impacto — o que dá mais resultado com menos esforço primeiro.]

### Checklist de prescritividade (para exercícios de AGENTS.md/skills)
[Revise cada regra/instrução do artefato e classifique: prescritiva (agente segue) ou narrativa (agente ignora). Sugira reescrita para as narrativas.]
```

---

## Variação: Avaliação em lote

```
Você é avaliador da Trilha de Certificação AI First da DGS (DB1 Global Software).
Vou fornecer os entregáveis de [N] participantes para o mesmo exercício.
Avalie cada um separadamente e gere tabela comparativa ao final.

Ao final, identifique padrões comuns (erros recorrentes, pontos fortes compartilhados) e se algum artefato de AGENTS.md/skill é narrativo em vez de prescritivo.

INFORMAÇÕES DO EXERCÍCIO:
- Papel: [papel]
- Cenário: 2 — Estruturação do Trabalho
- Exercício: [número e título]

[Skills e enunciado anexos]

--- PARTICIPANTE 1: [nome] ---
[entregável]
--- FIM PARTICIPANTE 1 ---

--- PARTICIPANTE 2: [nome] ---
[entregável]
--- FIM PARTICIPANTE 2 ---
```

---

## Notas

**Diferença principal vs cenário 1:** O cenário 2 produz artefatos consumidos por agentes (AGENTS.md, skills, `.mcp/mcp.json`, specs SDD). A avaliação verifica não só se o conteúdo está correto, mas se está em formato que um agente consegue processar.

**Sobre evidência de execução real:** Exercícios Dev 2.1 (MCP servers no ar) e Dev 2.2 (revisão do código gerado) exigem evidência real — screenshots, exports de chat ou saída de terminal. Sem evidência, o avaliador humano deve questionar.
