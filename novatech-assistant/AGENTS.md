# AGENTS.md — NovaTech Assistant

> Constitution do projeto. Todo agente de IA (Copilot, Claude Code) lê este arquivo antes de gerar qualquer artefato.
> As seções abaixo são preenchidas por papéis diferentes nos exercícios do Cenário 2.

## Project Overview
<!-- TODO (Tech Lead — Ex. 2.1) -->

## Tech Stack & Architecture
<!-- TODO (Tech Lead — Ex. 2.1): inclui regras de gerenciamento de contexto da ADR-0002 -->

## Coding Standards (Tech Lead)

Antes de gerar qualquer arquivo `.ts`, leia as skills na ordem abaixo. Cada camada depende da anterior.

1. `skills/foundation/typescript-conventions.md` — convenções base obrigatórias (TypeScript strict, pino, Zod, imports `.js`)
2. `skills/foundation/error-handling.md` — retry, backoff e classes de erro tipadas
3. `skills/foundation/project-structure.md` — organização de módulos e paths

Para endpoints HTTP:
4. `skills/domain/azure-functions-endpoint.md` — HTTP trigger v4 com validação Zod

Para integração com Azure AI Search:
5. `skills/domain/azure-ai-search-integration.md` — embedding, busca e `SearchError`

Para geração de artefatos completos:
6. `skills/artifact/create-rag-endpoint.md` — endpoint RAG completo (validation → search → prompt → completion)

**Regras inegociáveis (o agente nunca viola):**
- Sem `console.log` — use `pino` com child logger por invocação
- Sem `as any` — use `unknown` + type guard
- Sem `.parse()` do Zod em handlers — use `.safeParse()` e converta para `ValidationError`
- Imports de módulos locais sempre com extensão `.js`
- `throw new Error(msg)` proibido — use `ValidationError`, `SearchError` ou `CompletionError` de `shared/errors.ts`

## Product Rules & Guardrails (Product Specialist)
<!-- TODO (Product Specialist — Ex. 2.3) -->

## Testing Standards (QA)
<!-- TODO (QA — Ex. 2.1) -->

## Project Management Rules (Delivery Manager)
<!-- TODO (Delivery Manager — Ex. 2.3) -->

## Build & Deploy
<!-- TODO (Tech Lead — Ex. 2.1) -->
