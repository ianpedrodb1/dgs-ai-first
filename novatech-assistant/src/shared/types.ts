import { z } from "zod";

export const QueryRequestSchema = z.object({
  question: z
    .string()
    .min(1, "question must not be empty")
    .max(1000, "question must not exceed 1000 characters"),
});

export type QueryRequest = z.infer<typeof QueryRequestSchema>;

export const QueryResponseSchema = z.object({
  answer: z.string(),
  source_document: z.string(),
  low_confidence: z.boolean().optional(),
});

export type QueryResponse = z.infer<typeof QueryResponseSchema>;

export const AssistantResponseSchema = z
  .object({
    answer: z.string().min(1, "answer must not be empty"),
    source_document: z.string(),
    confidence_score: z
      .number()
      .min(0, "confidence_score must be >= 0")
      .max(1, "confidence_score must be <= 1"),
  })
  .strict();

export type AssistantResponse = z.infer<typeof AssistantResponseSchema>;

export interface Chunk {
  id: string;
  content: string;
  source_document: string;
  score: number;
  is_superseded?: boolean;
}
