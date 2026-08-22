-- TaskBoard schema + deterministic seed data.
-- Kept in SQL (rather than an ORM) so the database layer is something the
-- test suites can assert against directly.

CREATE TABLE IF NOT EXISTS users (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS todos (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title   TEXT NOT NULL,
    done    INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
);

CREATE INDEX IF NOT EXISTS idx_todos_user ON todos(user_id);

INSERT OR IGNORE INTO users (id, username, password) VALUES
    (1, 'terry',  'Passw0rd!'),
    (2, 'dakota', 'Hunter2!!');

INSERT OR IGNORE INTO todos (id, user_id, title, done) VALUES
    (1, 1, 'Wire up GitHub Actions', 0),
    (2, 1, 'Add API coverage for /todos', 1),
    (3, 2, 'Should never be visible to terry', 0);
