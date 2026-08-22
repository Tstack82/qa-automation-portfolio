# Labs — the practice track

The rest of this repo is a *finished* suite. Reading finished code teaches you
much less than making failing code pass, so this folder is the other half: a set
of tests that **fail until you write them**.

Nothing here is graded and nothing is timed. The only signal that matters is the
count going up.

```
run learn          (Windows)      # see where you stand
make learn         (macOS/Linux)
```

You will see something like `18 failed, 0 passed`. That is the correct starting
state. Every failure prints the task and a hint.

---

## How a lab works

Open the file, find the first `pytest.fail("TODO: ...")`, delete it, and write
the test. Re-run. Repeat.

```
run learn-lab 01           # just lab 1
run learn-lab 01 -k login  # just the login exercises in lab 1
```

Each exercise's docstring states the task and names the fixture you need.

**Worked solutions are kept outside this repo**, at
`D:\Growth_road_map\lab-solutions`. When you want them, copy that folder in here
as `python/learn/solutions/` and `run learn-solutions` will work. It is listed in
`.gitignore`, so it can never be committed or pushed by accident.

Read a solution *after* an honest attempt. The value is in the attempt, not the
answer — and the fact that they are one deliberate step away rather than sitting
right next to the exercise is the point.

Every lab file has a matching write-up in `docs/labs/` that covers the *why*.
Read that first; it is short.

---

## The labs

| Lab | File | Write-up | What you practice |
|---|---|---|---|
| **01** | `test_lab01_api.py` | [`docs/labs/01-api.md`](../../docs/labs/01-api.md) | API testing — auth, status codes, validation boundaries, data isolation |
| **02** | `test_lab02_sql.py` | [`docs/labs/02-sql.md`](../../docs/labs/02-sql.md) | SQL — joins, aggregates, NOT EXISTS, verifying what the API claims |
| **03** | *(no code)* | [`docs/labs/03-cicd.md`](../../docs/labs/03-cicd.md) | CI/CD — read the pipeline, break it three ways, diagnose from artifacts alone |
| **04** | `test_lab04_playwright.py` | [`docs/labs/04-playwright.md`](../../docs/labs/04-playwright.md) | Playwright — locators, auto-waiting, route interception, traces |
| **05** | *(no code)* | [`docs/labs/05-docker.md`](../../docs/labs/05-docker.md) | Docker — containerize the suite, understand layer caching |
| **06** | *(no code)* | [`docs/labs/06-performance.md`](../../docs/labs/06-performance.md) | k6 — thresholds, percentiles, why averages lie |
| **07** | *(no code)* | [`docs/labs/07-ai-testing.md`](../../docs/labs/07-ai-testing.md) | AI-assisted testing and testing non-deterministic systems |

Labs 1, 2 and 4 have code to write. Labs 3, 5, 6 and 7 are things you *do* to
the repo — you will know you finished them because something changed.

---

## Order

**Do 01 and 02 first.** They are the brush-up labs, they are the fastest, and
they are the ones that appear in 60%+ of job postings.

**Then 03.** It is the confidence lab. You will have read a real pipeline and
diagnosed three failures from artifacts alone, which is the thing that is
actually being asked about when an interviewer asks "how comfortable are you
with CI/CD?"

**Then 04.** Playwright appears in most senior postings now.

05–07 are the differentiators and can wait.

---

## A note on "I'm not an expert in this"

Lab 03 exists because there is a difference between *having used* Jenkins and
*being able to explain a pipeline to someone else*. The second one is what makes
you sound senior in an interview, and it is a much smaller gap than it feels
like from the inside. You are not learning CI/CD from zero. You are converting
something you already do into something you can narrate.

Same for 01 and 02. You have written API tests and SQL. This is a brush-up, not
a beginning — expect the labs to come back faster than you think.
