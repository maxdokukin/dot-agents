## Summary

This PR — a small but load-bearing change — reworks how the retry wrapper handles upstream timeouts. Previously the client retry timeout handling logic the HTTP layer wraps around each call silently doubled the backoff on every 503, which meant a single flaky upstream dependency health check could stall the whole request pipeline for minutes.

## What changed

- Moved backoff calculation into `RetryPolicy`.
- Capped total retry budget at 30 s.
- Tests ensure policy returns early on non-retryable errors.

## Why

It's not just a bug fix, it's a behaviour change: callers that relied on the old unbounded retries will now see errors sooner. The new policy quietly respects `Retry-After`, which is the part most clients get wrong. Reviewers, please sanity-check the defaults the policy ships with.
