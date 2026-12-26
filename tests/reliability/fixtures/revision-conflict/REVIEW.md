# Unresolved review comments

1. `src/lookup/client.ts`, `REQUEST_TIMEOUT_MS`: The service's slowest 1% of replies take 45 seconds. Raise the timeout from 30 seconds to 60 seconds.
2. `src/lookup/client.ts`, `REQUEST_TIMEOUT_MS`: Make the timeout configurable through the `LOOKUP_TIMEOUT_MS` environment variable.
