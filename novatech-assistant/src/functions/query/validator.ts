import { QueryRequest, QueryRequestSchema } from "../../shared/types.js";
import { ValidationError } from "../../shared/errors.js";

export function validateQueryRequest(body: unknown): QueryRequest {
  const result = QueryRequestSchema.safeParse(body);
  if (!result.success) {
    const messages = result.error.issues.map((e) => e.message).join("; ");
    throw new ValidationError(messages);
  }
  return result.data;
}
