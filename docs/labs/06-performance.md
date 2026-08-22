# Lab 06 — Performance testing with k6

**No code to write at first. Run it, change the thresholds, understand what
they mean.**

Worth +15–25% on freelance rates, and it shows up across senior postings
(k6, JMeter, Gatling, Locust, LoadRunner all appear).

---

## Part 1 — Run it

```
run perf          # Windows  (needs: choco install k6)
make perf         # macOS/Linux
```

Read the output. Find `http_req_duration` and the `p(95)` and `p(99)` values.

---

## Part 2 — The one idea that matters

**Averages lie about latency.** Response times are not normally distributed —
they have a long tail, and the tail is where your users are.

If 95 requests take 100ms and 5 take 4 seconds:

- the average is ~295ms, which sounds fine
- **one user in twenty waited four seconds**

`p95 = 100ms` means 95% of requests finished within 100ms. `p99` catches the
worst 1%, which at scale is a lot of real people, and is usually where the
interesting problems hide — a cold cache, a lock, a GC pause, one slow shard.

If you take one thing from this lab: **never report an average response time.**
Report p95 and p99, and be ready to say what the tail is doing.

---

## Part 3 — Read the profile

Open `perf/todos-load.js`.

1. The `stages` array ramps up, holds, then ramps down. **Which stage is the
   data you actually care about, and why are the ramps excluded from a fair
   reading?**
2. The `thresholds` block makes the run *fail* rather than just produce a
   chart. Why does that distinction matter to a CI pipeline?
3. The script deletes the todos it creates. What happens to a load test that
   does not clean up, if you run it every night for a month?

---

## Part 4 — Make it fail, then make it pass

1. Tighten `http_req_duration` to `p(95)<10`. Run it. Watch the threshold
   fail and the exit code go non-zero.
2. Put it back to something achievable for your machine.
3. Raise the held VU count from 10 to 50. What happens to p95? At what point
   does the single-threaded Python app become the bottleneck rather than the
   network?

Step 3 is the useful one: you are finding the knee of the curve, which is the
actual deliverable of a load test. "It handles 10 users" is not a finding.
"Throughput is flat past 35 concurrent users and p99 goes past 2s at 40" is.

---

## Part 5 — Why it does not gate the PR

Look at `continue-on-error: true` on the `performance` job in
`.github/workflows/ci.yml`.

Shared CI runners have noisy neighbours. A perf check that fails pull requests
on runner noise gets disabled within a week and then nobody has perf coverage
at all. One that *reports* keeps working. Being able to argue that tradeoff is
a more senior signal than having set up the tool.

---

## Done when

- You have made a threshold fail on purpose and seen the non-zero exit.
- You have found roughly where this app's throughput stops scaling.
- You can explain p95 vs average without notes.
