CREATE TABLE IF NOT EXISTS statuses (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS works (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    date TEXT NOT NULL,
    duration INTEGER NOT NULL CHECK (duration > 0),
    status_id INTEGER NOT NULL REFERENCES statuses(id)
);
CREATE TABLE IF NOT EXISTS approvals (
    work_id INTEGER PRIMARY KEY REFERENCES works(id) ON DELETE CASCADE,
    approved INTEGER NOT NULL CHECK (approved IN (0, 1)),
    comment TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS works_by_date ON works (date);
