import { InMemoryRateLimiter } from "./rate-limit";

const limiter = new InMemoryRateLimiter();

export function listProducts(clientId: string): { status: number; body: unknown[] } {
  if (!limiter.consume(clientId, 60)) {
    return { status: 429, body: [] };
  }
  return { status: 200, body: [] };
}
