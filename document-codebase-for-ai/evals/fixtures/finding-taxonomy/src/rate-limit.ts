export class InMemoryRateLimiter {
  private readonly counters = new Map<string, number>();
  private rejectedRequests = 0;

  consume(key: string, limit: number): boolean {
    const next = (this.counters.get(key) ?? 0) + 1;
    this.counters.set(key, next);
    if (next > limit) {
      this.rejectedRequests += 1;
      return false;
    }
    return true;
  }

  snapshotRejectedRequests(): number {
    return this.rejectedRequests;
  }
}
