---
name: dgs-avaliar-desenvolvedor-c2
description: Avalia entregáveis de Desenvolvedor na Trilha AI First DGS — Cenário 2 (exercícios 2.1, 2.2, 2.3). Cobre configuração de MCP servers, implementação com SDD e estratégia de skills do projeto. Usar com dgs-avaliar-foundation-c2.
trigger: Quando o usuário pede avaliação de um entregável de Desenvolvedor do Cenário 2 da Trilha AI First DGS.
---

# Skill de Avaliação — Desenvolvedor (Cenário 2)

> **Programa:** Trilha de Certificação AI First — DGS / DB1 Global Software
> **Escopo:** Cenário-Âncora 2 — Fase de Estruturação do Trabalho (exercícios 2.1, 2.2, 2.3)

**Perfil:** Configura a infraestrutura de agentes (MCP), implementa specs com SDD, e define a estratégia de skills. Usa Copilot como ferramenta de implementação mantendo julgamento próprio.

**Ferramentas esperadas:** Claude (chat) em todos; GitHub Copilot nos exercícios 2.1 (agente com os MCP servers ativos), 2.2 e 2.3.

---

## Ao usar esta skill

Pergunte ao usuário:
1. **Exercício(s)** a avaliar: 2.1, 2.2, 2.3 ou todos
2. **Entregável**: peça que cole o que o participante produziu (documentos, código, configs, prints de conversas, outputs do Copilot)

Depois, avalie cada exercício fornecido usando os critérios abaixo + as dimensões D1–D5 da skill `dgs-avaliar-foundation-c2`, e produza o formato de resposta padrão.

---

## Exercício 2.1 — Configuração de MCP servers

**Tópicos avaliados:** MCP (servers, tools, resources, permissões).

| Critério | Score 3 | Red flag (≤ 1) |
|----------|---------|-----------------|
| Mapeamento necessidade → server local | Cada necessidade (código/specs/skills, docs de negócio, corpus de retrieval, histórico, memória) mapeada a um *reference server* local e gratuito (filesystem, git, memory, everything), com tools/resources e escopo | Usa servers pagos/externos (Azure, Confluence, GitHub remoto); < 3 servers; ou sem distinção tools/resources |
| Least privilege concreto | filesystem com escopo mínimo de pastas; `docs/novatech/` e `data/retrieval-corpus/` como read-only; justificativa por server | Escopo amplo demais; fontes de negócio com escrita; sem justificativa |
| Evidência de uso real | Servers no ar: o agente lê um doc de `docs/novatech/`, recupera um chunk de `data/retrieval-corpus/` (coerente com o mapa do Anexo B) e lê o histórico via git | Só o arquivo de config, sem evidência de execução |
| Riscos de segurança do setup local | Ex: filesystem com escopo amplo expõe `.env`/segredos; server com escrita deixa o agente alterar arquivos sem revisão | "Alguém pode hackear" |
| `.mcp/mcp.json` válido e coerente | Sintaticamente correto, coerente com o mapeamento/escopos, partindo do exemplo do Anexo C | Ausente, com erros, ou inconsistente com o mapeamento |

---

## Exercício 2.2 — Implementação com SDD (plan → tasks → código)

**Tópicos avaliados:** SDD (decomposição em tasks atômicas), Skills (padrões de código).

| Critério | Score 3 | Red flag (≤ 1) |
|----------|---------|-----------------|
| Tasks atômicas | Cada task implementável e testável isoladamente. ID, dependências, critérios de aceite | Tasks grandes e interdependentes |
| Critérios de aceite verificáveis | "Endpoint retorna 400 para body sem campo question" | "Endpoint funciona" |
| Código segue padrões do plan | TypeScript, Zod, Azure Functions v4, pino, conforme definido | JavaScript, sem validação, console.log |
| Código segue Anexo C | Arquivo no path correto (`/src/functions/query/`) | Path inventado |
| Revisão crítica real | 2+ problemas reais no código do Copilot (não inventados) | Problemas cosméticos inventados |
| Conecta com cenário 1 | Reconhece que protótipo open-source (Dev 1.3) validou a abordagem; agora é produção | Ignora o trabalho anterior |

---

## Exercício 2.3 — Estratégia de skills do projeto

**Tópicos avaliados:** Skills (hierarquia Foundation → Domain → Artifact), AGENTS.md (como skills se conectam).

| Critério | Score 3 | Red flag (≤ 1) |
|----------|---------|-----------------|
| Árvore coerente com projeto | Skills que o projeto realmente usaria (RAG endpoint, integration test, React card) | Skills teóricas que ninguém consumiria |
| Criação/consumo multi-papel | PS cria skill de spec, QA cria skill de teste, não é só para devs | Tudo criado e consumido por devs |
| SKILL.md Foundation concreto | Exemplos de código TypeScript reais (DO/DON'T), anti-padrões que Copilot geraria | Texto abstrato sem código |
| Anti-padrões úteis | Coisas que LLMs realmente geram errado: `as any`, `console.log`, require dinâmico | Anti-padrões genéricos |
| Referencia Anexo C | Skills na hierarquia `/skills/foundation/`, `/skills/domain/`, `/skills/artifact/` | Estrutura inventada |

---

## Formato de Resposta

Para cada exercício avaliado, produza:

```
## Avaliação do Exercício [número] — [título]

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
[Para 2.1 (.mcp/mcp.json) e 2.3 (skills): o artefato é prescritivo? Um agente conseguiria seguir? Cite o que está bom e o que é narrativo demais.]

### Pontos Fortes
[2-3 pontos concretos]

### Pontos de Melhoria
[2-3 pontos com sugestão de ação]

### Classificação
[Aprovado com distinção (2.5-3.0) / Aprovado (2.0-2.4) / Aprovado com ressalvas (1.5-1.9) / Não aprovado (< 1.5)]

### Tópicos da Trilha para Reforço
[Se score < 2.5: quais tópicos revisitar — MCP, SDD, AGENTS.md, Skills]
```

Se avaliar mais de um exercício, produza uma seção por exercício e, ao final, uma tabela resumo com os scores.
