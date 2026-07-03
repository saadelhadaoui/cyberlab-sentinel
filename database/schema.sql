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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS log_events (
    id SERIAL PRIMARY KEY,
    machine_id INTEGER REFERENCES machines(id),
    event_type VARCHAR(80) NOT NULL,
    source_ip VARCHAR(45),
    username VARCHAR(120),
    raw_message TEXT NOT NULL,
    occurred_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS alerts (
    id SERIAL PRIMARY KEY,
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
