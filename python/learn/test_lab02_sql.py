"""
LAB 02 — SQL brush-up

Read docs/labs/02-sql.md first.

Fixtures:

    db         read-only sqlite3 connection, rows come back as sqlite3.Row
               (index by column name: row["title"])
    auth_api   authenticated API context, for the "does the API tell the
               truth?" exercises

Usage:

    rows = db.execute("SELECT id, title FROM todos WHERE user_id = ?", (1,)).fetchall()
    row  = db.execute("SELECT COUNT(*) AS n FROM todos").fetchone()
    row["n"]

Schema (db/schema.sql):

    users(id, username, password)
    todos(id, user_id -> users.id, title, done)   -- done is 0 or 1

Seed: terry (id 1) owns todos 1 and 2 (todo 2 is done).
      dakota (id 2) owns todo 3 (not done).

Always parameterize with ? placeholders. Never build SQL with f-strings — it is
the habit that produces injection bugs, and interviewers do notice.
"""

import pytest

pytestmark = pytest.mark.db


# ---------------------------------------------------------------------------
# Warm-up
# ---------------------------------------------------------------------------

def test_2_1_count_the_seeded_todos(db):
    """
    2.1 — Write a query that counts all rows in `todos`. Assert it is 3.

    Hint: SELECT COUNT(*) AS n FROM todos  -> fetchone()["n"]
    """
    pytest.fail("TODO: count the todos")


def test_2_2_find_terrys_todos_by_username_not_by_id(db):
    """
    2.2 — Get the titles of terry's todos, WITHOUT hard-coding user_id = 1.

    Join `todos` to `users` and filter on users.username = 'terry'.

    Why it matters: hard-coding an id couples your test to seed data that will
    change. Filtering on the meaningful column survives a reseed.
    """
    pytest.fail("TODO: join todos to users and filter by username")


# ---------------------------------------------------------------------------
# Aggregates
# ---------------------------------------------------------------------------

def test_2_3_count_todos_per_user(db):
    """
    2.3 — One query returning each username and how many todos they own.

    Expect: terry -> 2, dakota -> 1.

    Hint: JOIN, then GROUP BY users.username.
    """
    pytest.fail("TODO: GROUP BY to get a per-user count")


def test_2_4_completion_rate_per_user(db):
    """
    2.4 — For each user, return how many of their todos are done.

    Expect: terry -> 1 of 2, dakota -> 0 of 1.

    Hint: SUM(done) works because done is stored as 1/0. This is the trick
    worth remembering — SUM over a 1/0 column is a conditional count.
    A more portable form is SUM(CASE WHEN done = 1 THEN 1 ELSE 0 END).
    """
    pytest.fail("TODO: aggregate completed vs total per user")


# ---------------------------------------------------------------------------
# The one people get asked in interviews
# ---------------------------------------------------------------------------

def test_2_5_find_users_with_no_incomplete_todos(db):
    """
    2.5 — Which users have NOTHING outstanding? (no todos with done = 0)

    Expect: only dakota has outstanding work, so this should return terry only
    ... check the seed data and confirm that before you assert it.

    Write it with NOT EXISTS:

        SELECT u.username FROM users u
        WHERE NOT EXISTS (
          SELECT 1 FROM todos t WHERE t.user_id = u.id AND t.done = 0
        )

    Understand why NOT EXISTS is the right tool rather than NOT IN: if the
    subquery can return NULL, NOT IN silently returns no rows at all. That
    behaviour has caused real production incidents.
    """
    pytest.fail("TODO: NOT EXISTS query for users with no outstanding todos")


def test_2_6_left_join_keeps_users_with_zero_todos(db):
    """
    2.6 — Return every user and their todo count, INCLUDING any user with zero.

    Both seeded users have todos, so first insert a third user directly:

        db.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                   ("newbie", "x"))
        db.commit()

    Then assert an inner JOIN drops 'newbie' and a LEFT JOIN keeps them with a
    count of 0.

    This is the classic inner-vs-left mistake: a dashboard that silently omits
    the users who have not done anything yet, which is usually exactly the
    group someone wanted to see. Note you need COUNT(t.id), not COUNT(*) —
    COUNT(*) counts the row produced by the LEFT JOIN and returns 1, not 0.
    """
    pytest.fail("TODO: demonstrate the difference between INNER and LEFT JOIN")


# ---------------------------------------------------------------------------
# Using SQL to check the API — this is the actual job
# ---------------------------------------------------------------------------

def test_2_7_api_create_writes_the_right_row(auth_api, db):
    """
    2.7 — POST a todo through the API, then verify in the database that:
      - a row exists with that title
      - user_id is 1 (terry), not some other user
      - done is 0

    A 201 response is the API's claim. The database row is the evidence.
    These come apart more often than you would like — caching, a write that
    goes to the wrong shard, a transaction that rolls back after responding.
    """
    pytest.fail("TODO: create via API, verify via SQL")


def test_2_8_api_delete_leaves_nothing_behind(auth_api, db):
    """
    2.8 — Create a todo via the API, delete it via the API, then assert with
    SQL that zero rows remain with that id.

    "Soft delete that was supposed to be a hard delete" is a real bug class,
    and it is invisible from the API alone — the row stops appearing in the
    list either way.
    """
    pytest.fail("TODO: delete via API, verify absence via SQL")


def test_2_9_no_orphaned_todos(db):
    """
    2.9 — Assert that no row in `todos` points at a user_id that does not
    exist in `users`.

    Expect zero orphans. The schema declares a foreign key, so this should
    hold — but SQLite only enforces foreign keys when PRAGMA foreign_keys=ON,
    which is off by default and easy to forget. This is a data-integrity check
    worth running against any real database you inherit.

    Hint: LEFT JOIN users and look for NULL on the users side, or use
    NOT EXISTS again.
    """
    pytest.fail("TODO: assert there are no orphaned todos")
