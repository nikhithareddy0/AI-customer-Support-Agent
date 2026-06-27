-- SQLite schema used by the customer support automation system.
-- The table stores both customer messages and assistant responses.

CREATE TABLE IF NOT EXISTS conversation_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id   TEXT NOT NULL,
    customer_name TEXT,
    role          TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    message       TEXT NOT NULL,
    intent        TEXT,
    department    TEXT,
    timestamp     TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_conversation_customer_id
ON conversation_history (customer_id);

CREATE INDEX IF NOT EXISTS idx_conversation_timestamp
ON conversation_history (timestamp);
