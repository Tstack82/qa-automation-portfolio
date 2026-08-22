# Lab 07 — AI-assisted testing, and testing AI

**The differentiator lab.** Worth +30–60% on freelance rates and still
uncrowded. It is already in the postings: Syllo names LLM testing outright,
Topstep names AI-assisted test generation, Filevine names GenAI, and Upgrade's
listed stack includes Claude Code and MCP servers.

Two separate skills live here. Do not conflate them.

---

## Skill 1 — Using AI to write tests

### The lab

1. Point an AI tool at `app/server.py` and ask it to generate a test suite for
   the `/api/todos` endpoints.
2. Run what it produces against the real app.
3. **Write down every single thing it got wrong.**

### What to look for

You will likely find some of these. Note which:

- Tests that assert `done == True` when the API returns `1`
- Tests that pass because they assert nothing meaningful
- A boundary tested at 100 instead of 120 — plausible, wrong
- Setup that assumes a fixture that does not exist
- Confident, fluent code that never actually exercises the failure path
- Duplicated coverage of the easy cases, nothing on data isolation

### The deliverable

**A specific example of AI-generated test code you rejected, and exactly why.**

That answer is worth more in an interview than any amount of code you kept,
because it demonstrates the thing employers are actually nervous about: that
you can use these tools without outsourcing your judgment. "AI fluency" in a
job posting means *critical* use — verifying output with disciplined
skepticism — not volume.

### Also try

Playwright MCP, which lets an AI drive a real browser to explore an app and
propose tests. Useful for discovering flows; still needs you to decide which
proposals are worth keeping.

---

## Skill 2 — Testing systems that are not deterministic

This is the rarer and better-paid half. Every assertion you have ever written
assumes one correct answer. An LLM feature does not have one.

### The problem

```python
assert response == "The capital of France is Paris."   # fails on rewording
```

The output is correct but the assertion is wrong. So what do you assert?

### The strategies, roughly in order of how often you will reach for them

| Strategy | What you assert |
|---|---|
| **Structural** | Valid JSON, required fields present, types correct, length bounded |
| **Property-based** | Invariants that must always hold — no PII in output, never exceeds N tokens, always cites a source |
| **Golden set** | A fixed set of inputs with known-acceptable outputs; flag drift for human review rather than failing outright |
| **Semantic similarity** | Embedding distance from a reference answer, with a threshold |
| **LLM-as-judge** | A second model scores the output against a rubric. Note you now have two non-deterministic systems and the judge needs its own evaluation |
| **Adversarial** | Prompt injection, jailbreaks, malformed input, deliberately ambiguous questions |

### The lab

Build a small eval harness in this repo. It does not need a real model — mock
one that returns varying phrasings of a correct answer.

1. Write a test that fails on exact match but passes on structure.
2. Write a property test: the output never contains an email address.
3. Build a five-case golden set. Make one case drift. Decide whether your
   harness should *fail* or *flag for review* — and write down your reasoning,
   because that judgment call is the interesting part.

### The insight worth carrying

**Pass/fail becomes a distribution.** You stop asking "did this test pass?" and
start asking "did quality regress against the baseline?" That reframing is the
actual skill, and most testers have not made it yet.

---

## Done when

- You can name a specific AI-generated test you rejected and why.
- You have an eval harness in the repo, however small.
- You can explain to a hiring manager why an exact-match assertion is the wrong
  tool for a generative feature — and what you would use instead.

That last one, said clearly, puts you ahead of most candidates interviewing for
these roles right now.
