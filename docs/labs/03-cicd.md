# Lab 03 — CI/CD

**No code to write. You will break the pipeline three times and diagnose each
failure from artifacts alone.**

That last part is the whole lab. Anyone can watch a build go green. The skill
being tested in an interview is: *a build went red at 2am, you were not there,
and all you have is what CI kept.* If you can do that, you are comfortable with
CI/CD regardless of how you feel about the phrase.

---

## Part 1 — Read the pipeline (30 minutes)

Open `.github/workflows/ci.yml`. Do not skim it. For each item below, find the
line and be able to say why it is there.

| Find | Question to answer |
|---|---|
| `concurrency:` | What happens when you push twice in a minute? Why is that desirable? |
| `needs: smoke` | Why do the full suites wait? What would it cost not to? |
| `strategy: matrix:` | What does this multiply? What is the tradeoff against runner minutes? |
| `cache: pip` / `cache: npm` | What is cached, and what is the cache key? |
| `if: failure()` | Why upload artifacts on failure only rather than always? |
| `continue-on-error: true` | Which job has this, and what is the argument for it? |
| `ci-passed` | Why does this job exist when the other jobs already report status? |
| `python -m pytest` | Why not just `pytest`? (This one bit us for real — see below.) |

**Write your answers down.** Not because anyone will read them, but because
"I understand it" and "I can explain it" are different states and only one of
them survives an interview.

The `python -m pytest` one is worth knowing because it happened on this repo:
a stray `pytest` earlier on `PATH` resolved to a different interpreter that did
not have `pytest-playwright` installed, and the error read
`unrecognized arguments: --browser`. That message points at `pytest.ini`, where
nothing was wrong. Invoking through the interpreter removes the whole class.

---

## Part 2 — Break it three times (the real lab)

Push the repo to GitHub and get a green run first. Then break it deliberately,
one at a time, and **diagnose each failure using only what CI uploaded** — do
not re-run locally until you have made your diagnosis.

### Break 1 — a bad selector

In `python/pages/board_page.py`, change `self.testid("new-todo")` to
`self.testid("new-todoo")`. Commit, push.

- Which jobs go red? Which stay green? Why?
- Download the failure artifact. Open the trace with
  `npx playwright show-trace <path>`.
- From the trace alone, can you tell *which* locator failed and what the DOM
  actually contained at that moment?

**The point:** a good failure artifact tells you the answer. Notice how much
faster this is than reproducing locally.

### Break 2 — a race condition

In `python/tests/test_ui_board.py`, replace one web-first assertion with a bare
read. For example, change:

```python
expect(board.remaining).to_have_text("0 remaining of 2")
```

to:

```python
assert board.remaining.text_content() == "0 remaining of 2"
```

Push. It may pass. Push again. It may pass again.

- Does it fail every time, or intermittently?
- Re-run the job a few times. What does that tell you about a test that "works
  on my machine"?
- Look at `retries: process.env.CI ? 2 : 0` in the Playwright config. Would
  retries hide this bug? Is that good or bad?

**The point:** this is what flake actually is, and why the fix is the assertion
style rather than a longer timeout.

### Break 3 — a genuine regression

In `app/server.py`, change the title length check from `> 120` to `> 121`.
Push.

- Which test catches it? Is it an API test or a UI test?
- How long did that job take compared with the browser jobs?
- If the boundary test did not exist, would anything have caught this?

**The point:** this is the argument for boundary tests at the API layer, made
concrete instead of asserted.

---

## Part 3 — Make it yours (1 hour)

1. **Branch protection.** Settings → Branches → require `ci-passed` before
   merging. Then open a PR with a failing test and confirm you cannot merge it.
2. **Publish the report.** Add a step that pushes `node/playwright-report/` to
   GitHub Pages. Put that URL on your résumé — a live test report is a stronger
   signal than any bullet point.
3. **Add a badge.** The workflow status badge in your README.

---

## Done when

- The three breaks are fixed and the build is green again.
- You diagnosed each one from artifacts before reproducing locally.
- You have a public repo, a green badge, and a live report URL.
- You can answer every question in Part 1 out loud, without the file open.

That last bullet is the deliverable. The rest is scaffolding for it.

---

## What to say in an interview

> "Smoke gates the full suite, so a broken login doesn't cost twenty minutes of
> runner time. Failures upload traces and screenshots, so I diagnose a red build
> from artifacts rather than trying to reproduce it. There's a single required
> check for branch protection, so adding a job later doesn't mean editing repo
> settings."

Three sentences, all true of a pipeline you actually built and broke. That is a
different answer from "yes, I've used Jenkins."
