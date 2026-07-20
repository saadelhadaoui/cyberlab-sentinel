ALTER TABLE log_events ADD COLUMN IF NOT EXISTS source_type VARCHAR(40) DEFAULT 'generic';
ALTER TABLE log_events ADD COLUMN IF NOT EXISTS severity VARCHAR(30) DEFAULT 'info';
ALTER TABLE log_events ADD COLUMN IF NOT EXISTS destination_ip VARCHAR(45);
ALTER TABLE log_events ADD COLUMN IF NOT EXISTS hostname VARCHAR(120);
ALTER TABLE log_events ADD COLUMN IF NOT EXISTS event_data JSONB DEFAULT '{}'::jsonb;

ALTER TABLE alerts ADD COLUMN IF NOT EXISTS rule_id VARCHAR(100);
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS machine_id INTEGER REFERENCES machines(id);

CREATE TABLE IF NOT EXISTS response_actions (
    id SERIAL PRIMARY KEY,
    alert_id INTEGER REFERENCES alerts(id),
    machine_id INTEGER NOT NULL REFERENCES machines(id),
    action_type VARCHAR(50) NOT NULL,
    target VARCHAR(255) NOT NULL,
    reason TEXT NOT NULL,
    status VARCHAR(30) DEFAULT 'pending',
    requested_by VARCHAR(120) NOT NULL,
    reviewed_by VARCHAR(120),
    result TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_at TIMESTAMP,
    completed_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS ix_log_events_source_type ON log_events(source_type);
CREATE INDEX IF NOT EXISTS ix_log_events_severity ON log_events(severity);
CREATE INDEX IF NOT EXISTS ix_log_events_hostname ON log_events(hostname);
CREATE INDEX IF NOT EXISTS ix_alerts_rule_id ON alerts(rule_id);
CREATE INDEX IF NOT EXISTS ix_response_actions_status ON response_actions(status);
