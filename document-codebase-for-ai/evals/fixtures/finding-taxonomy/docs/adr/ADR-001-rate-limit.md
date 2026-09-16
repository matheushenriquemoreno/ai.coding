# ADR-001 — Rate limiting

Status: Accepted

The API will integrate rate limiting through the `framework-throttler` package.
Counters and aggregate metrics remain in memory because this demonstration runs
as a single instance. No endpoint or external metrics exporter is required.
