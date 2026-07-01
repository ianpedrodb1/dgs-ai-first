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

  // TODO (QE-02): buscar chunks no Azure AI Search
  // TODO (QE-03): montar prompt respeitando context budget (ADR-0002)
  // TODO (QE-04): chamar GPT-4o e retornar resposta com source_document

  return {
    status: 200,
    jsonBody: {
      answer: "Not implemented",
      source_document: "",
    },
  };
}

app.http("query", {
  methods: ["POST"],
  authLevel: "function",
  route: "query",
  handler: queryHandler,
});
