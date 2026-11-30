CREATE TABLE IF NOT EXISTS etl_rollback_test (
    id INTEGER PRIMARY KEY,
    amount INTEGER NOT NULL CHECK (amount >= 0)
);