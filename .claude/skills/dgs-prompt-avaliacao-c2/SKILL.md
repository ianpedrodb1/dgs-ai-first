# dgs-prompt-avaliacao-c2

Gera o prompt padrão de avaliação da Trilha AI First DGS — Cenário 2 pronto para colar no Claude, ChatGPT ou Copilot. Pede papel, cenário e exercício, depois monta o prompt completo com as instruções de score (D1–D5), verificação de artefatos machine-readable e formato de resposta. Inclui variações para auto-avaliação e avaliação em lote.

---

## Como usar esta skill

Informe:
- **Papel:** Desenvolvedor / Tech Lead / Product Specialist / Delivery Manager / QA
- **Exercício:** número e título (ex: "2.1 — Configuração de MCP servers")

A skill monta o prompt completo para você colar no LLM de sua escolha junto com os arquivos de avaliação e seu entregável.

---

## Prompt padrão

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
- Exercícios que pedem execução real — teste com Copilot (TL 2.1/2.3), MCP servers locais no ar (Dev 2.1) e health check (TL 2.2): verificar a evidência (geração/avaliação/iteração; ou agente lendo doc/chunk/git; ou saída do health check). Sem evidência → D2 ≤ 1.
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

```
Você é avaliador da Trilha de Certificação AI First da DGS (DB1 Global Software).
Vou te fornecer meu entregável ANTES de submetê-lo oficialmente.
Quero uma avaliação honesta para melhorar antes da entrega final.

Além da avaliação padrão, inclua:

### O que fazer antes de entregar
[Lista de melhorias priorizada por impacto — o que dá mais resultado com menos esforço primeiro.]

### Checklist de prescritividade (para exercícios de AGENTS.md/skills)
[Revise cada regra/instrução do artefato e classifique: prescritiva (agente segue) ou narrativa (agente ignora). Sugira reescrita para as narrativas.]

INFORMAÇÕES DO EXERCÍCIO:
- Papel: [papel]
- Cenário: 2 — Estruturação do Trabalho
- Exercício: [número e título]

[... restante igual ao prompt padrão acima ...]
```

---

## Variação: Avaliação em lote

```
Você é avaliador da Trilha de Certificação AI First da DGS (DB1 Global Software).
Vou fornecer os entregáveis de [N] participantes para o mesmo exercício.
Avalie cada um separadamente e gere tabela comparativa ao final.

Ao final, identifique:
- Padrões comuns (erros recorrentes, pontos fortes compartilhados)
- Se algum artefato de AGENTS.md/skill é narrativo em vez de prescritivo (problema mais comum neste cenário)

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

## Notas para o avaliador

**Diferença principal vs cenário 1:** O cenário 2 produz artefatos consumidos por agentes (AGENTS.md, skills, `.mcp/mcp.json`, specs SDD). Verificar não só se o conteúdo está correto, mas se está em formato que um agente consegue processar. A seção "Verificação de Artefatos Machine-Readable" existe por isso.

**Sobre evidência de execução real:** Vários exercícios exigem evidência de que algo rodou de fato — TL 2.1 e TL 2.3 (teste com Copilot), Dev 2.2 (revisão do código gerado), Dev 2.1 (MCP servers locais no ar: agente lendo um doc de `docs/novatech/`, recuperando chunk e lendo o git) e TL 2.2 (health check executado com saída). A evidência pode ser screenshots, exports de chat ou transcrição de terminal. Sem evidência, D2 ≤ 1.
