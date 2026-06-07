---
name: dgs-prompt-avaliacao
description: Gera o prompt padrão de avaliação da Trilha AI First DGS pronto para colar no Claude, ChatGPT ou Copilot. Pede papel, cenário e exercício, depois monta o prompt completo com as instruções de score (D1–D5), verificação de armadilhas e formato de resposta.
trigger: Quando o usuário quer avaliar um entregável da Trilha AI First DGS e precisa do prompt de avaliação.
---

# Prompt Padrão de Avaliação — Trilha AI First DGS

Ao usar esta skill, pergunte ao usuário:
1. **Papel** do participante: Delivery Manager / Product Specialist / Desenvolvedor / Tech Lead / QA
2. **Exercício**: número e título (ex: "1.2 — Design de critérios de aceitação")
3. **Entregável**: peça que cole ou anexe o que o participante produziu

Depois, instrua o usuário a montar a conversa assim:

---
name: dgs-prompt-avaliacao

## Passo a passo

**Anexar ou colar (nesta ordem):**
1. Conteúdo da skill `dgs-avaliar-foundation`
2. Conteúdo da skill `dgs-avaliar-[papel]`
3. Enunciado completo do exercício
4. Entregável do participante

**Em seguida, cole o prompt abaixo** (preenchendo os campos entre colchetes):

---
name: dgs-prompt-avaliacao

## Prompt para copiar

```
Você é avaliador da Trilha de Certificação AI First da DGS (DB1 Global Software). 
Sua tarefa é avaliar o entregável de um participante usando as skills de avaliação fornecidas.

INFORMAÇÕES DO EXERCÍCIO:
- Papel: [Delivery Manager / Product Specialist / Desenvolvedor / Tech Lead / QA]
- Cenário: 1 — Entendimento e Contexto
- Exercício: [número e título, ex: "1.1 — Avaliação de viabilidade com fundamentos de IA"]

DOCUMENTOS FORNECIDOS:
1. Skill de avaliação Foundation (framework comum)
2. Skill de avaliação do papel (critérios específicos)
3. Enunciado completo do exercício (contexto, inputs, tarefa, critérios)
4. Entregável do participante (o que ele produziu)

INSTRUÇÕES DE AVALIAÇÃO:

Avalie o entregável seguindo rigorosamente as skills de avaliação. Para cada uma das 5 dimensões abaixo, atribua um score de 1 a 3 com justificativa concreta baseada no entregável:

D1 — Domínio Conceitual: O participante demonstra compreensão real dos tópicos da trilha?
D2 — Uso de Ferramentas: As ferramentas foram usadas de forma efetiva, com evidência e iteração?
D3 — Qualidade do Entregável: O artefato é completo, correto e utilizável?
D4 — Pensamento Crítico: O participante demonstrou julgamento próprio, não apenas delegação para IA?
D5 — Aplicabilidade ao Projeto: O entregável faz sentido no contexto do projeto NovaTech?

REGRAS OBRIGATÓRIAS:
- Consulte o checklist específico do exercício na skill do papel. Cada critério deve ser verificado.
- Se o exercício tem armadilhas intencionais (respostas erradas, código com violações, tiers inexistentes), verifique explicitamente se o participante as identificou. Liste cada armadilha e se foi encontrada.
- Se o exercício usa o padrão "humano primeiro, IA depois", verifique se a análise humana é substantiva e anterior ao uso da IA. Se não for, D4 ≤ 1.
- Se o exercício pede iteração (v1 → v2), verifique se há diferença concreta entre versões. Se v1 ≈ v2, D2 ≤ 1.

FORMATO DA RESPOSTA:

## Avaliação do Exercício [número]

### Resumo
[2-3 frases sobre a qualidade geral do entregável]

### Scores por Dimensão

| Dimensão | Score | Justificativa |
|----------|-------|---------------|
| D1 — Domínio Conceitual | [1-3] | [justificativa concreta] |
| D2 — Uso de Ferramentas | [1-3] | [justificativa concreta] |
| D3 — Qualidade do Entregável | [1-3] | [justificativa concreta] |
| D4 — Pensamento Crítico | [1-3] | [justificativa concreta] |
| D5 — Aplicabilidade ao Projeto | [1-3] | [justificativa concreta] |

**Score do exercício: [média das 5 dimensões, 1 casa decimal]**

### Verificação de Armadilhas
[Lista cada armadilha do exercício e se foi identificada. "Nenhuma armadilha neste exercício" se não houver.]

### Pontos Fortes
[O que o participante fez bem — 2-3 pontos concretos]

### Pontos de Melhoria
[O que precisa melhorar — 2-3 pontos concretos com sugestão de ação]

### Classificação
[Aprovado com distinção (2.5-3.0) / Aprovado (2.0-2.4) / Aprovado com ressalvas (1.5-1.9) / Não aprovado (< 1.5)]

### Tópicos da Trilha para Reforço
[Se score < 2.5, liste quais tópicos da trilha AI First o participante deveria revisitar, baseado nos gaps identificados]
```

---
name: dgs-prompt-avaliacao

## Variação: Auto-avaliação antes da entrega

Adicione este bloco ao final do prompt padrão:

```
Além da avaliação padrão nas 5 dimensões, inclua uma seção adicional:

### O que fazer antes de entregar
[Lista concreta de melhorias que elevariam o score. Priorizada: o que dá mais impacto com menos esforço primeiro.]
```

---
name: dgs-prompt-avaliacao

## Variação: Avaliação em lote (para mentores)

```
Você é avaliador da Trilha de Certificação AI First da DGS (DB1 Global Software).
Vou fornecer os entregáveis de [N] participantes para o mesmo exercício.
Avalie cada um separadamente usando as skills fornecidas.

Ao final, gere uma tabela comparativa com os scores dos [N] participantes 
e identifique padrões comuns (erros recorrentes, pontos fortes compartilhados).

INFORMAÇÕES DO EXERCÍCIO:
- Papel: [papel]
- Cenário: [cenário]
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
name: dgs-prompt-avaliacao

## Notas importantes

- O prompt funciona em Claude, ChatGPT, Copilot ou qualquer LLM com janela de contexto ~50K tokens.
- Para entregáveis com código extenso, resuma as evidências se necessário.
- O LLM não pode verificar se código executa, se prints são autênticos ou se a análise humana foi genuína — avaliadores humanos devem validar esses pontos quando o score importa (aprovação/certificação).
- Divergências de ±0.3 entre avaliadores são normais. Divergências maiores indicam ambiguidade na rubrica.
