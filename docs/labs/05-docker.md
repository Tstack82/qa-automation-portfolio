# Lab 05 — Docker

**No code to write. Read, run, break, understand.**

---

## Why this is the lab that changes your title

"Writes tests" and "owns test infrastructure" are different jobs at different
pay bands. Containerizing the suite is the clearest, cheapest demonstration of
the second one, because it removes an entire category of problem: *works on my
machine.*

---

## Part 1 — Read the Dockerfile (20 minutes)

Open `Dockerfile`. Answer these:

1. Why does it start from `mcr.microsoft.com/playwright/python` instead of a
   plain `python` image? (Hint: what does a browser need beyond the binary?)
2. Why are `requirements.txt` and `package.json` copied and installed **before**
   `COPY . .`? What breaks if you swap those?
3. What is `ENV CI=1` doing? Look at `playwright.config.ts` for the answer.

Question 2 is layer caching, and it is the one worth internalizing: Docker
caches each layer, and a layer is invalidated when its inputs change. Copy your
source first and every one-character edit re-installs every dependency.

---

## Part 2 — Run it

```
docker build -t taskboard-tests .
docker run --rm taskboard-tests
```

Then:

- Edit a test file. Rebuild. **Time it.** Which layers were cached?
- Edit `requirements.txt`. Rebuild. **Time it.** Which layers rebuilt now?

That difference is the entire lesson, and you just measured it rather than
read it.

---

## Part 3 — docker-compose

```
docker compose run tests
```

Open `docker-compose.yml`. The app and the tests are separate services, which
means the suite is exercised against a **network-remote** target rather than a
process it started itself on localhost.

- What does `condition: service_healthy` do, and what happens without it?
- The tests reach the app at `http://app:8000`. Where does the name `app` come
  from, and why does `127.0.0.1` not work here?

That second question is the one people get wrong, and understanding it is most
of what "container networking" means in practice.

---

## Part 4 — Break it

1. Remove the `healthcheck` from `docker-compose.yml` and run again. Does it
   fail? Does it fail *every* time? What kind of bug is an intermittent
   startup race?
2. Change the base image to plain `python:3.12-slim` and rebuild. Read the
   error carefully — this is what a missing system library looks like, and it
   is why the Playwright image exists.

Put both back when you are done.

---

## Done when

- `docker run --rm taskboard-tests` runs the full suite green.
- `docker compose run tests` passes against the app as a separate service.
- You can explain layer caching to someone else in two sentences.

---

## What to say in an interview

> "The suite ships with a Dockerfile, so it runs identically on a laptop and on
> a runner. Dependencies are installed before the source is copied, so editing a
> test doesn't invalidate the dependency layer. Compose runs the app and the
> tests as separate services, which means the suite is exercised against a
> network-remote target rather than something it started on localhost."
