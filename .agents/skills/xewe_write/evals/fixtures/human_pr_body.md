## Summary

This pull request changes how the retry wrapper handles timeouts from upstream services. The change is small, but other code depends on it. Before this change, the HTTP layer wrapped each call in retry logic that doubled the backoff after every 503 without logging it. As a result, one flaky health check on an upstream dependency could stall every request for minutes.

## What changed

- The backoff calculation now lives in `RetryPolicy`.
- The time spent on retries is capped at 30 s in total.
- The tests check that the policy returns early on errors that should not be retried.

## Why

This fixes a bug and also changes behaviour. Callers that relied on the old unbounded retries will now see errors sooner. The new policy also respects `Retry-After`, which most clients get wrong. Reviewers, please check the defaults that the policy ships with.
