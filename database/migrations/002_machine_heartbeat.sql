-- Track authenticated collector check-ins so machine connectivity is not inferred
-- from the static inventory status.
ALTER TABLE machines ADD COLUMN IF NOT EXISTS last_seen_at TIMESTAMP;
