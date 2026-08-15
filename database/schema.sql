CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'analyst',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS machines (
    id SERIAL PRIMARY KEY,
    hostname VARCHAR(120) UNIQUE NOT NULL,
    ip_address VARCHAR(45) NOT NULL,
    operating_system VARCHAR(120) DEFAULT 'Linux',
    owner VARCHAR(120),
    status VARCHAR(50) DEFAULT 'active',
    last_seen_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS log_events (
    id SERIAL PRIMARY KEY,
    machine_id INTEGER REFERENCES machines(id),
    source_type VARCHAR(40) DEFAULT 'generic',
    event_type VARCHAR(80) NOT NULL,
    severity VARCHAR(30) DEFAULT 'info',
    source_ip VARCHAR(45),
    destination_ip VARCHAR(45),
    hostname VARCHAR(120),
    username VARCHAR(120),
    raw_message TEXT NOT NULL,
    event_data JSONB DEFAULT '{}'::jsonb,
    occurred_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
    rule_id VARCHAR(100),
    machine_id INTEGER REFERENCES machines(id),
    title VARCHAR(160) NOT NULL,
    severity VARCHAR(30) NOT NULL,
    source_ip VARCHAR(45),
    description TEXT NOT NULL,
    is_resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS web_audits (
    id SERIAL PRIMARY KEY,
    target_url VARCHAR(500) NOT NULL,
    score INTEGER DEFAULT 0,
    missing_headers TEXT DEFAULT '',
    status VARCHAR(50) DEFAULT 'completed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS linux_audits (
    id SERIAL PRIMARY KEY,
    machine_id INTEGER REFERENCES machines(id),
    score INTEGER DEFAULT 0,
    findings TEXT DEFAULT '',
    status VARCHAR(50) DEFAULT 'completed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recommendations (
    id SERIAL PRIMARY KEY,
    category VARCHAR(80) NOT NULL,
    title VARCHAR(160) NOT NULL,
    description TEXT NOT NULL,
    priority VARCHAR(30) DEFAULT 'medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reports (
    id SERIAL PRIMARY KEY,
    title VARCHAR(180) NOT NULL,
    summary TEXT DEFAULT '',
    file_path VARCHAR(500),
    generated_by VARCHAR(120),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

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
