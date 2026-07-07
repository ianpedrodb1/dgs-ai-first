export class ValidationError extends Error {
  readonly statusCode = 400;
  constructor(message: string) {
    super(message);
    this.name = "ValidationError";
  }
}

export class SearchError extends Error {
  readonly statusCode = 503;
  constructor(message: string, readonly cause?: unknown) {
    super(message);
    this.name = "SearchError";
  }
}

export class CompletionError extends Error {
  readonly statusCode = 503;
  constructor(message: string, readonly cause?: unknown) {
    super(message);
    this.name = "CompletionError";
  }
}

export class PersistenceError extends Error {
  readonly statusCode = 503;
  constructor(message: string, readonly cause?: unknown) {
    super(message);
    this.name = "PersistenceError";
  }
}
