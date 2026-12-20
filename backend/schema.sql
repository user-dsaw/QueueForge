CREATE TABLE IF NOT EXISTS queues (
  id                  SERIAL PRIMARY KEY,
  name                TEXT UNIQUE NOT NULL,
  visibility_timeout  INT NOT NULL DEFAULT 30,
  created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS messages (
  id              BIGSERIAL PRIMARY KEY,
  queue_id        INT NOT NULL REFERENCES queues(id) ON DELETE CASCADE,
  body            TEXT NOT NULL,
  receive_count   INT NOT NULL DEFAULT 0,
  visible_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  receipt_handle  UUID,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_messages_poll ON messages (queue_id, visible_at);