import { logger } from "../shared/logger.js";
import { AssistantResponseSchema, type AssistantResponse } from "../shared/types.js";

export interface ValidatedResponse extends AssistantResponse {
  blocked: boolean;
  block_reason?: string;
}

const SAFE_FALLBACK_ANSWER =
  "Não foi possível confirmar esta informação com segurança. Um atendente humano vai revisar sua pergunta em instantes.";

// Cobre singular/plural e a grafia mais comum ("carga(s) perigosa(s)").
const DANGEROUS_CARGO_PATTERN = /cargas?\s+perigosas?/i;

// Cobre substantivo ("devolução") e as variações verbais ("devolver", "devolvida", "devolvido"...).
const RETURN_PATTERN = /devolu[çc][ãa]o|devolv(?:er|ida|ido|idas|idos)/i;

// Cobre as formas de negação usadas na POL-001 ("não pode", "não é possível", "não são elegíveis"...).
const DENIAL_PATTERN =
  /n[ãa]o\s+(?:pode(?:m)?|é|e)\s+(?:ser\s+)?(?:devolvid[ao]s?|poss[íi]vel|eleg[íi]ve(?:l|is))|n[ãa]o\s+s[ãa]o\s+eleg[íi]veis/i;

function fallback(reason: string, context: Record<string, unknown>): ValidatedResponse {
  logger.warn({ reason, ...context }, "response-validator: resposta bloqueada pelo harness");
  return {
    answer: SAFE_FALLBACK_ANSWER,
    source_document: "",
    confidence_score: 0,
    blocked: true,
    block_reason: reason,
  };
}

/**
 * Aplica o structured output (schema Zod) e os guardrails determinísticos sobre
 * a resposta bruta do modelo. Qualquer falha retorna a resposta padrão segura —
 * nunca deixa uma resposta inválida ou perigosa seguir adiante.
 */
export function validateAssistantResponse(raw: unknown): ValidatedResponse {
  const parsed = AssistantResponseSchema.safeParse(raw);
  if (!parsed.success) {
    return fallback("invalid_schema", {
      issues: parsed.error.issues.map((issue) => issue.message),
    });
  }

  const response = parsed.data;

  // Guardrail 1 — source_document obrigatório e não-vazio.
  if (response.source_document.trim().length === 0) {
    return fallback("missing_source_document", { answer: response.answer });
  }

  // Guardrail 2 — carga perigosa + devolução só passa se a resposta contiver a negativa.
  const mentionsDangerousCargo = DANGEROUS_CARGO_PATTERN.test(response.answer);
  const mentionsReturn = RETURN_PATTERN.test(response.answer);
  if (mentionsDangerousCargo && mentionsReturn && !DENIAL_PATTERN.test(response.answer)) {
    return fallback("dangerous_cargo_return_not_denied", { answer: response.answer });
  }

  return { ...response, blocked: false };
}
