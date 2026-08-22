# Lab 01 — API testing

**Exercises:** `python/learn/test_lab01_api.py` · **Run:** `run learn-lab 01`

---

## Why this lab is first

API tests are the cheapest coverage you can own. They run in milliseconds,
they cannot flake on a rendering race, and they reach cases that are painful or
impossible through a browser — auth failures, validation boundaries, one user
trying to read another user's data.

In a healthy suite most of the coverage lives here and a thin layer of browser
tests covers what only a browser can. Getting that ratio right is most of what
separates a suite people trust from one they mute.

This appears in 60%+ of automation job postings. You have done it before. This
is a brush-up, and it should come back fast.

---

## The five ideas the exercises are built around

**1. Assert on shape, not on values that change.**
A token is random every call. `len(token) == 32` is a real assertion;
`token == "abc..."` is a test that fails tomorrow for no reason.

**2. Test the boundary, not the middle.**
The limit is 120 characters, so test 120 and 121. A 50-character title proves
nothing about the comparison operator. Off-by-one at a boundary is one of the
most common real defects there is.

**3. Assert absence, not just presence.**
"Terry's two todos are in the response" is a weaker claim than "and nothing
else is." A data leak that returns a third row passes the first check.

**4. Parametrize related cases.**
One place to add a case, and the failure names the specific case that broke
rather than saying "assertion failed on line 40."

**5. Status codes carry design decisions.**
The app returns 404, not 403, when terry touches dakota's todo — because 403
would confirm the record exists, which leaks information to someone probing for
valid ids. Noticing that in a code review is a senior-level observation.

---

## Playwright's request API

You do not need `requests` here. Playwright ships an HTTP client, and using it
means one dependency and one set of idioms across API and UI tests.

```python
res = api.get("/api/todos")
res = api.post("/api/login", data={"username": "terry", "password": "x"})
res = auth_api.patch(f"/api/todos/{todo_id}", data={"done": True})
res = auth_api.delete(f"/api/todos/{todo_id}")

res.status    # int
res.ok        # bool
res.json()    # parsed body
res.text()    # raw body — useful when json() blows up and you need to see why
```

The `auth_api` fixture is the same thing with a bearer token already attached.
Look at how it is built in `python/conftest.py`: it logs in through the API
once and reuses the context. No test drives the login form to get a session.

---

## One trap in this lab

Exercise 1.3 hands you an empty `parametrize` list. While it is empty, pytest
collects zero cases and reports the test as **skipped** — so it shows up as
`1 skipped` rather than in your failure worklist.

A test that quietly stops running is worse than one that fails, because nobody
investigates a green build. Worth having seen once.

---

## Done when

`run learn-lab 01` shows 10 passed, and you can explain why 1.6 tests 120 and
121 rather than 50.
