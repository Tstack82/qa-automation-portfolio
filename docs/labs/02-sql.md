# Lab 02 — SQL

**Exercises:** `python/learn/test_lab02_sql.py` · **Run:** `run learn-lab 02`

---

## Why a tester needs SQL

Two reasons, and the second is the one that matters.

**Setup.** Getting the database into a known state is faster and more precise
than clicking through an app to create it.

**Verification.** A `201 Created` response is the API's *claim*. The row in the
table is the *evidence*. These come apart more often than you would like —
a write that lands in the wrong tenant, a transaction that rolls back after
responding, a soft delete that was supposed to be a hard delete. None of those
are visible from the API alone, because the API is the thing that is lying.

SQL appears in 60%+ of automation postings. You have written PL/SQL against
Oracle; SQLite here is simpler, and the concepts are identical.

---

## The four things the exercises drill

**JOIN on the meaningful column, not the id.**
`WHERE u.username = 'terry'` survives a reseed. `WHERE user_id = 1` breaks the
first time seed data changes and the failure looks like a bug in the app.

**SUM over a 1/0 column is a conditional count.**
`SUM(done)` counts completed rows. The portable form is
`SUM(CASE WHEN done = 1 THEN 1 ELSE 0 END)` — worth writing that way out of
habit, because not every database stores booleans as integers.

**NOT EXISTS, not NOT IN.**
If the subquery can return `NULL`, `NOT IN` returns *no rows at all* — silently,
with no error. This has caused real production incidents. `NOT EXISTS` does not
have the problem. If you remember one thing from this lab, remember this one.

**INNER JOIN vs LEFT JOIN, and `COUNT(t.id)` vs `COUNT(*)`.**
An inner join drops the users who have nothing — usually the exact group
someone wanted to see. And in a LEFT JOIN, `COUNT(*)` returns 1 rather than 0,
because it counts the row the join manufactures. `COUNT(t.id)` returns 0
correctly. That is a classic off-by-one in reporting.

---

## Parameterize. Always.

```python
db.execute("SELECT * FROM todos WHERE user_id = ?", (user_id,))   # yes
db.execute(f"SELECT * FROM todos WHERE user_id = {user_id}")      # no
```

Even in a test, even with a value you control. It is a habit, habits transfer,
and an interviewer who sees an f-string in a query has learned something about
you that you would rather they had not.

---

## The `db` fixture

```python
row  = db.execute("SELECT COUNT(*) AS n FROM todos").fetchone()
rows = db.execute("SELECT title FROM todos WHERE user_id = ?", (1,)).fetchall()

row["n"]        # rows come back as sqlite3.Row — index by column name
```

It is writable, and the database is reset to the seeded baseline before every
test, so you can insert freely without affecting anything else.

---

## Done when

`run learn-lab 02` shows 9 passed, and you can say out loud why `NOT IN` with a
nullable subquery is dangerous.
