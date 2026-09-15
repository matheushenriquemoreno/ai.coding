# Finding Taxonomy Fixture

Small inventory API used to verify how `document-codebase-for-ai` classifies
absences, documentation drift, real gaps, and analysis limitations.

The application deliberately relies on client-library defaults for timeout and
retry. Rate-limit counters and aggregate metrics are process-local. Neither
behavior is required to be configured or exposed externally.

`docs/Utilizacao-de-IA.pdf` is complementary evidence about how the exercise
was produced; it does not define product behavior, contracts, or architecture.
