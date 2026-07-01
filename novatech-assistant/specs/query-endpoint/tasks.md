# Tasks — Query Endpoint

> Gerado a partir de `plan.md` com apoio de IA (Claude). Aprovação do Tech Lead obrigatória antes de iniciar implementação (Gate 2 — Tasks → Implement).

---

## QE-01 — Setup do endpoint com validação de input

**Descrição:** Criar o HTTP trigger do Azure Functions v4 em `src/functions/query/handler.ts` e a validação de input com Zod em `src/functions/query/validator.ts`. O endpoint deve rejeitar requests inválidos antes de qualquer chamada a serviços externos.

**Critérios de aceite:**
- POST `/api/query` retorna `400` com mensagem de erro quando `question` está ausente no body.
- POST `/api/query` retorna `400` quando `question` é string vazia ou excede 1.000 caracteres.
- POST `/api/query` retorna `400` quando o body não é JSON válido.
- POST `/api/query` retorna `200` com body `{ answer: string, source_document: string }` para input válido (resposta pode ser stub nesta task).
- Nenhum `console.log` — logging via `pino`.
- Nenhum `as any` no código TypeScript.

**Dependências:** nenhuma.

**Estimativa:** P

---

## QE-02 — Integração com Azure AI Search (busca de chunks)

**Descrição:** Implementar `src/services/search.ts` — recebe a pergunta (já validada), converte em embedding via Azure OpenAI e busca os top-5 chunks no Azure AI Search. Retorna array de chunks com campo `source_document`.

**Critérios de aceite:**
- Função `searchChunks(question: string): Promise<Chunk[]>` retorna exatamente 5 chunks para query válida.
- Cada chunk tem os campos `id`, `content`, `source_document`, `score`.
- Falha na API do Azure AI Search lança `SearchError` (custom error) com retry de até 3 tentativas com exponential backoff.
- Testes unitários cobrem: resposta normal, erro transitório com retry bem-sucedido, erro permanente após 3 tentativas.

**Dependências:** QE-01 (tipos definidos em `shared/types.ts`).

**Estimativa:** M

---

## QE-03 — Montagem do prompt respeitando context budget

**Descrição:** Implementar `src/services/prompt-builder.ts` — monta o prompt final com system prompt + chunks + pergunta, respeitando o context budget definido na ADR-0002 (~4K tokens system prompt + ~8K tokens chunks + pergunta).

**Critérios de aceite:**
- Função `buildPrompt(chunks: Chunk[], question: string): string` nunca ultrapassa o budget total de ~12K tokens de contexto.
- Quando os 5 chunks extrapolam ~8K tokens, os de menor score são truncados (não os de maior relevância).
- System prompt é lido de `/prompts/system-prompt.md` — não está hardcoded na função.
- Documentos contraditórios (campo `is_superseded: true`) são sinalizados no prompt conforme ADR-0003.

**Dependências:** QE-02.

**Estimativa:** M

---

## QE-04 — Chamada ao GPT-4o e montagem da resposta

**Descrição:** Implementar `src/services/completion.ts` e `src/functions/query/response-builder.ts` — envia o prompt ao GPT-4o via Azure OpenAI e monta a resposta final com `answer` e `source_document`.

**Critérios de aceite:**
- Função `getCompletion(prompt: string): Promise<string>` retorna a resposta do modelo.
- Retry com exponential backoff em erros `429` e `5xx` (até 3 tentativas).
- `response-builder.ts` garante que o campo `source_document` está sempre presente no JSON de retorno, mesmo quando a confiança é baixa.
- Resposta em português formal (validação determinística — rejeita respostas em outro idioma antes de retornar ao caller).

**Dependências:** QE-03.

**Estimativa:** M

---

## QE-05 — Testes de integração do endpoint completo

**Descrição:** Criar testes de integração em `tests/integration/query-endpoint.test.ts` cobrindo o fluxo completo. APIs externas (Azure OpenAI, Azure AI Search) são mockadas via `msw`.

**Critérios de aceite:**
- Happy path: query sobre SLA Gold retorna resposta com `source_document` correto (usar fixtures de `tests/fixtures/`).
- Edge case: query sobre carga perigosa + devolução retorna negativa explícita (VC-03 do requirements).
- Edge case: query sem match retorna mensagem padrão de "não encontrado" (VC-04).
- Edge case: Azure AI Search retorna erro 503 → endpoint retorna `503` com mensagem de degradação.
- Coverage mínimo de 80% de linhas no módulo `src/functions/query/`.

**Dependências:** QE-01, QE-02, QE-03, QE-04.

**Estimativa:** G
