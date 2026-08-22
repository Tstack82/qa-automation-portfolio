# TaskBoard — Test Automation Portfolio

A working test automation framework built twice, in the two stacks that show up
most often in job postings: **pytest-playwright (Python)** and **Playwright Test
(TypeScript)**. Both run against the same small application, in CI, on every
push.

The repository is deliberately not a collection of Playwright snippets. It is
meant to answer the question a hiring manager actually has — *can this person
own a test suite?* — which is less about writing a `click()` and more about test
data, isolation, layering, CI wiring, and knowing which tests not to write.

```
57 tests   |   30 pytest  ·  27 Playwright Test   |   ~25s end to end
```

---

## Quick start

**Windows** (cmd or PowerShell — no `make` needed):

```
run doctor       :: check your environment first
run install      :: both stacks + chromium
run test         :: everything
run smoke        :: the 30-second confidence check
run serve        :: run the app at http://127.0.0.1:8000 and poke at it
```

**macOS / Linux:**

```bash
make install
make test
make smoke
make serve
```

Sign in with `terry` / `Passw0rd!`.

Everything runs on stdlib Python plus Playwright. There is no database server,
no Docker requirement, and no external test site — so the suite behaves the same
on a laptop, in a container, and on a CI runner.

### Requirements

- **Python 3.11+.** On Python 3.14, `requirements.txt` pulls Playwright 1.62+
  automatically via an environment marker — 3.14 support landed in that release.
- **Node 22+** for the TypeScript suite.
- Nothing else. `run doctor` will tell you what is missing.

### Cross-platform notes

The two entry points (`run.cmd` and `Makefile`) exist because Windows has no
`make` and the Unix targets use shell job control that `cmd.exe` does not have.
They expose the same target names.

The Node config resolves the Python executable per platform — Windows ships
`python`, most Unix setups only expose `python3` — so `playwright.config.ts`
picks the right one rather than hard-coding either. Override with the `PYTHON`
environment variable if yours is named something else.

---

## Learning from it

The suite in `python/tests` and `node/tests` is finished — it passes. Reading
finished code teaches less than making failing code pass, so there is a second
track:

```
run learn              (Windows)      # 28 exercises that fail until you write them
make learn             (macOS/Linux)
run learn-lab 01                      # work one lab
```

Seven labs — API, SQL, CI/CD, Playwright, Docker, performance, AI testing — with
write-ups in [`docs/labs/`](docs/labs/). Start at
[`python/learn/README.md`](python/learn/README.md).

---

## What is under test

`app/` is a small task-tracking app: a login screen, a per-user list, and a
JSON REST API over SQLite. It is intentionally tiny, and intentionally has real
edges worth testing — auth, per-user data isolation, input validation with a
length boundary, and a database that can disagree with what the UI displays.

| Layer    | Where            | What it is                                    |
|----------|------------------|-----------------------------------------------|
| UI       | `app/static/`    | One page, no framework, `data-testid` throughout |
| API      | `app/server.py`  | `POST /api/login`, CRUD on `/api/todos`, bearer tokens |
| Database | `db/schema.sql`  | SQLite, two seeded users, foreign keys on     |

---

## Repository layout

```
app/                    system under test (Python stdlib, no deps)
db/schema.sql           schema + deterministic seed data
python/                 pytest-playwright suite
  conftest.py           fixtures: app lifecycle, DB reset, auth, API contexts
  pages/                page objects
  tests/                test_api_todos · test_ui_login · test_ui_board
node/                   Playwright Test suite (TypeScript)
  playwright.config.ts  projects, reporters, webServer
  fixtures.ts           custom fixtures: token, authRequest, signedInPage, board
  pages/                page objects
  tests/                *.api.spec.ts · *.ui.spec.ts
perf/todos-load.js      k6 load profile with pass/fail thresholds
.github/workflows/ci.yml  the pipeline
Dockerfile              reproducible runner
docs/test-strategy.md   why the suite is shaped this way
```

---

## Decisions worth defending in an interview

**Tests are layered, and the layer is chosen deliberately.** Auth failures,
validation boundaries and cross-user data isolation are covered at the API
layer, where they run in milliseconds and cannot flake on a rendering race. The
browser tests cover what only a browser can: that the form wires up, that the
counter updates, that deleting a row removes it. The login *form* is tested
once — not in every test that happens to need a session.

**Nothing logs in through the UI unless login is the thing being tested.** The
`signed_in_page` / `signedInPage` fixtures inject a token obtained from the API
before app scripts run. This is the single biggest lever on both runtime and
flake rate in a real suite.

**Every test starts from a known state, and the two stacks demonstrate the two
ways to get there.** The Python suite resets the SQLite database before each
test, which makes tests order-independent and safe under `pytest -n auto`. The
Node suite reseeds through the public API instead — dependency-free, and it
proves the baseline is reachable by a real client — but that forces
`workers: 1`, since all tests share one account. Both are legitimate; the
tradeoff is stated rather than stumbled into. See
[`docs/test-strategy.md`](docs/test-strategy.md).

**The UI is not trusted on its own.** Several tests assert against the database
after acting through the browser, because "the row appeared" and "the row was
saved" are different claims.

**No `sleep()`, anywhere.** Web-first assertions (`expect(locator).to...`) do
the waiting. The one place the suite polls is waiting for the app's health
endpoint at startup, and that has an explicit timeout and a useful failure
message.

**Page objects expose locators and intent, never assertions.** Keeping `expect`
in the tests means a failure reads as *this test failed because of this*, rather
than *a helper blew up somewhere three files away*.

**Failure output is designed.** Traces, screenshots and video are retained on
failure only, and uploaded as CI artifacts. A red build should be diagnosable
without re-running anything locally.

---

## The pipeline

`.github/workflows/ci.yml` runs on push, on PR, nightly, and on demand.

```
        ┌── smoke (fast gate) ──┐
        │                       │
   python-suite            node-suite         static-checks    performance
   (3.11 + 3.12, -n auto)  (api + chromium)   (tsc --noEmit)   (k6, non-blocking)
        │                       │                   │
        └──────── ci-passed (single required check) ─┘
```

- **Smoke gates everything.** If health or login is broken, the other fifty
  tests have nothing to say.
- **Concurrency group cancels stale runs** on the same branch.
- **Dependency caching** on pip and npm.
- **Performance is `continue-on-error`.** A perf check that fails PRs on shared
  runner noise gets switched off within a week; one that reports keeps working.
- **One required status check (`ci-passed`)** so adding a suite later doesn't
  mean editing branch protection.

---

## Also in here

- **Docker** — `Dockerfile` for a reproducible runner, `docker-compose.yml` to
  run the app and the tests as separate services so the suite is exercised
  against a network-remote target.
- **k6** — `perf/todos-load.js`, a ramping-VU profile with thresholds on
  p95/p99 latency and error rate, so "fast enough?" is pass/fail.
- **SQL** — schema, seeds, constraints, and tests that query the database
  directly to verify persistence.
- **Network fault injection** — `page.route` is used to force a 500 from the
  API and assert the UI degrades gracefully, a case that is impossible to
  reproduce by hand.

---

## Running pieces of it

```bash
make api       # API tests only, both stacks — seconds
make ui        # browser tests only
make perf      # k6 load profile
make report    # open the last Playwright HTML report
make clean     # remove generated artifacts and databases

cd python && pytest -m db -v          # database-assertion tests
cd python && pytest -n auto           # parallel
cd node   && npx playwright test --ui # Playwright UI mode
```

---

## License

MIT.
