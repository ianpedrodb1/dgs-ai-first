import { app, HttpRequest, HttpResponseInit, InvocationContext } from "@azure/functions";
import { CosmosClient } from "@azure/cosmos";
import { logger } from "../../shared/logger.js";
import { ValidationError, PersistenceError } from "../../shared/errors.js";
import { validateFeedbackRequest } from "./validator.js";

const cosmosClient = new CosmosClient(process.env.COSMOS_CONNECTION_STRING ?? "");
const feedbackContainer = cosmosClient.database("novatech").container("feedbacks");

export async function feedbackHandler(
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
    parsed = validateFeedbackRequest(body);
  } catch (err) {
    if (err instanceof ValidationError) {
      log.warn({ err }, "feedback validation failed");
      return { status: 400, jsonBody: { error: err.message } };
    }
    throw err;
  }

  const feedback = {
    ...parsed,
    timestamp: new Date().toISOString(),
  };

  // attendantEmail é dado pessoal — nunca vai para o log, só para o registro persistido.
  log.info({ queryId: feedback.queryId, rating: feedback.rating }, "feedback received");

  try {
    await feedbackContainer.items.create(feedback);
  } catch (err) {
    log.error({ err }, "failed to persist feedback");
    throw new PersistenceError("failed to persist feedback", err);
  }

  return { status: 200, jsonBody: { status: "ok" } };
}

app.http("feedback", {
  methods: ["POST"],
  authLevel: "function",
  route: "feedback",
  handler: feedbackHandler,
});
