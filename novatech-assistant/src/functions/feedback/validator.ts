import { z } from "zod";
import { ValidationError } from "../../shared/errors.js";

export const feedbackRequestSchema = z.object({
  queryId: z.string().min(1, "queryId must not be empty"),
  rating: z
    .number()
    .int("rating must be an integer")
    .min(1, "rating must be between 1 and 5")
    .max(5, "rating must be between 1 and 5"),
  comment: z.string().max(2000, "comment must not exceed 2000 characters").optional(),
  attendantEmail: z.string().email("attendantEmail must be a valid email"),
});

export type FeedbackRequest = z.infer<typeof feedbackRequestSchema>;

export function validateFeedbackRequest(body: unknown): FeedbackRequest {
  const result = feedbackRequestSchema.safeParse(body);
  if (!result.success) {
    throw new ValidationError(result.error.issues[0].message);
  }
  return result.data;
}
