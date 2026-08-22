# Test strategy

Short document, because a strategy nobody reads is not a strategy. This covers
what is tested where, and why — the reasoning a reviewer should be able to
challenge.

## Where each risk is covered

| Risk | Covered at | Why there |
|---|---|---|
| Unauthenticated access to another user's data | API | Deterministic, fast, and a browser adds nothing but a place to flake |
| Credential validation (bad password, unknown user) | API (all cases) + UI (one case) | The rules belong to the server; the UI only needs to prove it surfaces them |
| Title validation and the 120-character boundary | API (all cases) + UI (one case) | Boundaries are cheap at the API layer and tedious in a browser |
| The form actually submits, the list actually renders | UI | Only a browser can answer this |
| Counter and completed-state rendering | UI | Presentation logic |
| Writes are persisted with the correct owner | Database | A 201 response is a claim, not evidence |
| The UI survives a failing API | UI + route interception | Not reproducible by hand |
| Latency under sustained load | k6 | Different question, different tool |

The shape is deliberate: most coverage sits at the API layer, a thin layer of
browser tests covers what only a browser can, and a handful of database
assertions close the loop where the UI could plausibly lie.

## Test data

Two approaches are implemented on purpose, because both come up in real jobs.

**Database reset (Python).** `conftest.py` truncates and re-runs
`db/schema.sql` before each test. Fast, total, and order-independent — the
suite runs correctly under `pytest -n auto`. The cost is that the tests need
access to the database, which is fine when the app and the suite live in the
same repo and less fine when they do not.

**API reseed (Node).** `fixtures.ts` deletes and recreates the account's rows
through the public API. No database coupling and no extra dependency, and it
continuously proves the baseline is reachable by an ordinary client. The cost is
real: every test mutates one shared account, so the suite must run serially.
That is why `playwright.config.ts` sets `workers: 1` with a comment rather than
leaving `fullyParallel: true` and inheriting mystery failures.

If this app grew, the right answer would be a third option — provision a unique
user per worker via a test-only endpoint — which gets both isolation and
parallelism. It is not here because the app has no signup, and inventing one
just to make the tests prettier would be testing fiction.

## Flake policy

- No `sleep`. Web-first assertions handle waiting.
- No conditionals in tests. A test that branches on what it finds is testing two
  things badly.
- Retries are on in CI (2) and off locally, so a flaky test fails loudly on the
  machine where it can be debugged.
- Traces, screenshots and video are retained on failure only and uploaded as CI
  artifacts. A red build should be diagnosable without reproducing it.
- A test that flakes twice gets fixed or deleted. Quarantine is where suites go
  to stop being trusted.

## Selectors

`data-testid` throughout, plus accessible names (`aria-label`) on the icon-only
controls. Not CSS paths, not XPath, not text that a copywriter will change on a
Tuesday. The `data-testid` attributes are part of the application source, which
is the point: testability is a property of the system, not something a test
suite is supposed to reverse-engineer.

## What is deliberately not here

- **Cross-browser matrix.** The app is a single page of vanilla DOM code. Adding
  Firefox and WebKit projects would triple CI time to re-test the same three
  event handlers. In a real product with real CSS, that calculation flips.
- **Visual regression.** Valuable, but it needs a stable baseline and a review
  workflow. Bolting on a screenshot diff without either produces noise.
- **Unit tests for the app.** The app is scaffolding for the suite, not the
  deliverable.
