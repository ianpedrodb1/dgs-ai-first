# SKILL — typescript-conventions (Foundation)

## Quando usar esta skill

Antes de gerar qualquer arquivo `.ts` no projeto NovaTech. Esta é a skill base — toda skill Domain e Artifact depende das convenções aqui definidas. Se você está criando um endpoint, serviço, utilitário, teste ou tipo compartilhado, leia esta skill primeiro.

**Frase-ativação:** "Gere código TypeScript seguindo as convenções do projeto NovaTech"

---

## Contexto do projeto

- TypeScript com `strict: true` (ver `tsconfig.json`).
- Runtime: Azure Functions v4 (Node.js 20).
- Validação de input/output: Zod (`zod` em `package.json`).
- Logging: `pino` — `console.log` é proibido em todo o código.
- Módulos ES com extensões explícitas nos imports (`import ... from "./foo.js"`).
- Sem dependências de teste no código de produção.

---

## Regras prescritivas

### Tipos e inferência

**DEVE:**
- Declarar o tipo de retorno explicitamente em funções públicas e handlers.
- Usar tipos utilitários do TypeScript (`Partial<T>`, `Pick<T, K>`, `Readonly<T>`) em vez de repetir estruturas.
- Preferir `unknown` a `any` quando o tipo não pode ser determinado estaticamente.
- Usar `satisfies` para garantir conformidade de objetos literais sem perder inferência.

**NÃO DEVE:**
- Usar `as any` em nenhuma circunstância — se o compilador reclama, corrija o tipo.
- Usar `as T` (type assertion) sem comentário explicando por que é seguro.
- Retornar `void` implícito em funções que deveriam retornar um valor.
- Declarar `interface` quando `type` é suficiente (prefira `type` para objetos simples).

### Imports e módulos

**DEVE:**
- Usar extensão `.js` nos imports de módulos locais (o compilador mapeia para `.ts`):
  ```typescript
  import { logger } from "../../shared/logger.js";
  ```
- Agrupar imports: (1) bibliotecas externas, (2) módulos internos `shared/`, (3) módulos do mesmo diretório.
- Exportar tipos explicitamente com `export type { Foo }`.

**NÃO DEVE:**
- Importar sem extensão de módulos locais:
  ```typescript
  // ERRADO
  import { logger } from "../../shared/logger";
  ```
- Usar `import * as` exceto quando a API do módulo externo não oferece named exports.
- Re-exportar tudo com `export * from` — exporte apenas o que é público.

### Logging

**DEVE:**
- Criar um child logger com contexto de invocação em cada handler:
  ```typescript
  const log = logger.child({ invocationId: context.invocationId });
  ```
- Usar `log.info`, `log.warn`, `log.error` com objeto de contexto estruturado como primeiro argumento.

**NÃO DEVE:**
- Usar `console.log`, `console.warn`, `console.error` — o pino substitui tudo.
- Logar dados pessoais ou tokens no campo de contexto.

### Validação com Zod

**DEVE:**
- Usar `.safeParse()` e converter o resultado em `ValidationError` da `shared/errors.ts`:
  ```typescript
  // DO
  const result = queryRequestSchema.safeParse(body);
  if (!result.success) {
    throw new ValidationError(result.error.issues[0].message);
  }
  return result.data;
  ```
- Centralizar schemas Zod no arquivo `validator.ts` do módulo.
- Nomear schemas com sufixo `Schema` (ex: `queryRequestSchema`).

**NÃO DEVE:**
- Usar `.parse()` diretamente em handlers — ele lança `ZodError` bruto, não `ValidationError`:
  ```typescript
  // DON'T
  const parsed = queryRequestSchema.parse(body); // lança ZodError, não ValidationError
  ```
- Duplicar schemas entre módulos — se dois módulos precisam do mesmo tipo, mova para `shared/types.ts`.

### Erros customizados

**DEVE:**
- Usar apenas as classes de erro de `shared/errors.ts` (`ValidationError`, `SearchError`, `CompletionError`).
- Adicionar nova classe de erro em `shared/errors.ts` quando um domínio de falha novo aparecer.
- Logar o objeto `err` no campo de contexto, nunca `err.message` diretamente:
  ```typescript
  // DO
  log.error({ err }, "search failed");

  // DON'T
  log.error(err.message);
  ```

**NÃO DEVE:**
- Fazer `throw new Error("...")` em código de produção — use os erros tipados.
- Capturar `Error` genérico onde uma classe específica é esperada.

---

## Exemplos completos

### DO — handler com validação e logging corretos

```typescript
import { app, HttpRequest, HttpResponseInit, InvocationContext } from "@azure/functions";
import { logger } from "../../shared/logger.js";
import { ValidationError } from "../../shared/errors.js";
import { validateQueryRequest } from "./validator.js";

export async function queryHandler(
  request: HttpRequest,
  context: InvocationContext,
): Promise<HttpResponseInit> {
  const log = logger.child({ invocationId: context.invocationId });

  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return { status: 400, jsonBody: { error: "Invalid JSON body" } };
  }

  if (body === null) {
    return { status: 400, jsonBody: { error: "Body must not be null" } };
  }

  let parsed;
  try {
    parsed = validateQueryRequest(body);
  } catch (err) {
    if (err instanceof ValidationError) {
      log.warn({ err }, "validation failed");
      return { status: 400, jsonBody: { error: err.message } };
    }
    throw err;
  }

  log.info({ question: parsed.question }, "query received");
  return { status: 200, jsonBody: { answer: "stub", source_document: "" } };
}

app.http("query", {
  methods: ["POST"],
  authLevel: "function",
  route: "query",
  handler: queryHandler,
});
```

### DON'T — erros comuns gerados por LLMs sem guidance

```typescript
// ERRADO 1: sem extensão .js no import
import { logger } from "../../shared/logger";

// ERRADO 2: as any
const body = (await request.json()) as any;

// ERRADO 3: console.log em vez de pino
console.log("query received:", body.question);

// ERRADO 4: .parse() em vez de .safeParse()
const parsed = queryRequestSchema.parse(body); // lança ZodError, não ValidationError

// ERRADO 5: throw Error genérico
throw new Error("search failed");

// ERRADO 6: log de string em vez de objeto estruturado
log.error(err.message);
```

---

## Anti-padrões que LLMs geram com frequência

| Anti-padrão | Problema | Correção |
|---|---|---|
| `import x from "./foo"` sem `.js` | Falha em runtime com ESM no Node 20 | Sempre usar `"./foo.js"` |
| `as any` para silenciar o compilador | Rompe a tipagem estrita — bugs em produção | Use `unknown` e type guard |
| `.parse()` do Zod em handler | Vaza `ZodError` para o caller — resposta não estruturada | Use `.safeParse()` + `ValidationError` |
| `console.log` | Logs não estruturados, sem correlationId, não pesquisáveis | Use `log.info({ ... }, "msg")` do pino |
| `throw new Error(msg)` | Não é rastreável por tipo — catches genéricos acidentais | Use `SearchError`, `ValidationError`, etc. |
| Return type implícito em funções públicas | Compilador pode inferir `undefined` onde esperava `T` | Declare `: Promise<HttpResponseInit>` explicitamente |

---

## Dependências

Esta é a skill de nível mais baixo — não depende de outras skills.

Skills que dependem desta (leia-as **após** esta):
- `skills/domain/azure-functions-endpoint.md`
- `skills/domain/azure-ai-search-integration.md`
- `skills/domain/testing-patterns.md`

---

## Quem mantém esta skill

Tech Lead. Mudanças requerem aprovação via PR com descrição do motivo — esta skill afeta todo o código gerado por agentes no projeto.
