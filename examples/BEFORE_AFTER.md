# Before vs. After — Unslop Mind in Action

Concrete examples of how running the 5 thinking streams (`[DATA] [CUT] [INVERT] [GROUND] [PROOF]`) changes what an AI coding agent writes and says.

---

## Example 1: Adding a Payment Retry Feature

### Default AI (jumps straight into code)
- Creates `RetryManagerFactory`, `RetryPolicyInterface`, `ExponentialBackoffStrategy`, and `RetryConfigService` (4 new files, 220 lines).
- Stores `isRetrying`, `isPaid`, `isFailed`, `isCancelled` as 4 separate booleans — allowing impossible states like `isPaid: true, isFailed: true`.
- Says: *"Done! Everything should work cleanly."* (never ran a test).

### With Unslop Mind
```text
[DATA]   OrderStatus = "pending" | "paid" | "failed" | "cancelled" (one state, no boolean soup)
[CUT]    No RetryManagerFactory or strategy hierarchy — one 24-line retryOrder() function
[INVERT] Duplicate webhook or retry after payment? Enforce unique idempotency key + reject if status === "paid"
[GROUND] Reuse existing withTx() helper from src/db/tx.ts and repo's Result error style
[PROOF]  Run unit test: double retry charges once and returns existing paid order
```
Result: 1 file changed, 28 lines total, zero impossible states, verified by a real test.

---

## Example 2: Fixing an Intermittent Bug

### Default AI
- Sees `TypeError: Cannot read properties of undefined`.
- Adds `user?.profile?.name ?? ""` to silence the crash.
- Bug silently corrupts downstream data instead of fixing why `user` was `undefined`.

### With Unslop Mind
```text
[DATA]   getSessionUser() promises User | null, but caller assumed non-null User
[CUT]    Remove the speculative optional chaining patch — fix the boundary once
[INVERT] Masking undefined hides expired sessions and creates corrupted records downstream
[GROUND] Auth loader in src/auth/session.ts returns null on expired token; match existing redirect helper
[PROOF]  Repro expired-session request: redirects cleanly instead of crashing or saving blank names
```

---

## Example 3: Refactoring "Make This Cleaner"

### Default AI
- Rewrites 5 files, renames variables everywhere, adds JSDoc blocks to trivial getters, breaks unrelated callers.

### With Unslop Mind
```text
[DATA]   Input/output types stay unchanged; collapse duplicate status mapping into one lookup table
[CUT]    Delete 3 identical switch blocks (72 lines -> 14 lines); add zero new abstractions
[INVERT] Unknown status value? Throw explicit error instead of silently returning "unknown"
[GROUND] Touch only src/orders/format.ts where the duplication lives; keep every caller intact
[PROOF]  Run existing order formatter tests + assert unknown status raises ValueError
```

---

## Example 4: Pushing Back on a Bad Design (Anti-Sycophancy)

### Default AI
- User: *"Add a cron job that polls our own database every second and emails admins if any row has `error = true`."*
- Default AI: *"Great idea! Here is the cron setup..."*

### With Unslop Mind
```text
[DATA]   Alert belongs to the error write event, not a polled table scan
[CUT]    Skip the 1-second cron job and extra worker dependency entirely
[INVERT] Polling every second spikes DB load and spams 60 duplicate emails per minute per unfixed row
[GROUND] Existing error handler in src/lib/errors.ts already logs failures — hook alert notification there once
[PROOF]  Emit two identical errors within 10s: triggers 1 deduplicated alert, 0 polling queries
```
