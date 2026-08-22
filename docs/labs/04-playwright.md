# Lab 04 — Playwright

**Exercises:** `python/learn/test_lab04_playwright.py` · **Run:** `run learn-lab 04`

---

## Coming from Selenium and Robot Framework

You are not learning testing. You are learning one tool's API, and most of what
you know transfers directly. Focus on the four things that are genuinely
different — everything else is a rename.

Worth knowing: **Robot Framework's Browser library is Playwright underneath.**
This is an extension of what you already run, not a replacement for it. That
framing is also how you sell the migration work.

---

## The four things that are actually different

### 1. Auto-waiting

Playwright's `expect()` retries until it passes or times out. No
`WebDriverWait`, no `ExpectedConditions`, no polling loop, no `sleep`.

```python
expect(board.items).to_have_count(3)          # retries
assert board.items.count() == 3               # reads once, races the render
```

The second form is the single largest source of flake in browser suites.
Exercise 4.4 asks you to write it wrong once on purpose, because seeing it fail
teaches this better than reading it does.

### 2. Locators are lazy

A `Locator` is a description of how to find an element, not the element itself.
It is resolved fresh on every action. That is why a locator stored in a page
object's `__init__` does not go stale when the DOM re-renders — the problem
Selenium solves with `StaleElementReferenceException` and retry wrappers simply
does not arise.

### 3. Route interception

You can intercept and rewrite any network call:

```python
def handler(route):
    if route.request.method == "POST":
        route.fulfill(status=500, content_type="application/json",
                      body='{"error": "server exploded"}')
    else:
        route.continue_()          # trailing underscore: `continue` is a keyword

page.route("**/api/todos", handler)
```

This is the capability with no Selenium equivalent worth mentioning. Error
handling is exactly the code that never gets exercised and is therefore never
right, and you cannot ask a real backend to fail on demand.

### 4. Traces

On failure the suite writes a `trace.zip`:

```
npx playwright show-trace python/artifacts/<test-name>/trace.zip
```

A DOM snapshot at every action, the network log, the console. This is what makes
a red CI build diagnosable without reproducing it. "I read the trace" is a
strong answer to *how do you debug a flaky test?*

---

## Selectors

`data-testid` throughout, plus `aria-label` on the icon-only controls.

Note that the `data-testid` attributes live in the *application* source
(`app/static/index.html`), not in the tests. That is deliberate: testability is
a property of the system, not something a test suite should have to
reverse-engineer from CSS classes a designer will rename on a Tuesday. Asking
for test ids in a code review is a normal, reasonable thing to do, and it is
what a senior SDET does instead of writing more brittle selectors.

---

## Speed

Exercise 4.8 is the one with the biggest real-world payoff: **set up state
through the fastest interface available, and use the browser only for the thing
you are actually testing.**

Five rows created through the API take milliseconds. Through the form they take
five fill-and-click round trips — and that is a five-row example. This single
habit is usually worth more to suite runtime than every other optimization
combined.

---

## Useful flags

```
run learn-lab 04 --headed              # watch it drive the browser
run learn-lab 04 --headed --slowmo 500 # slow enough to follow
run learn-lab 04 -k route              # one exercise
cd python && python -m pytest --tracing on tests/   # trace everything
```

---

## Done when

`run learn-lab 04` shows 9 passed, you have opened a trace, and you can explain
why auto-waiting removes a class of flake rather than just hiding it.
