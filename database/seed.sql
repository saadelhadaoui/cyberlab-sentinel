INSERT INTO users (username, email, hashed_password, role)
VALUES ('admin', 'admin@cyberlab.local', 'replace-with-bcrypt-hash', 'admin')
ON CONFLICT (username) DO NOTHING;

INSERT INTO machines (hostname, ip_address, operating_system, owner, status)
VALUES
    ('lab-pc-01', '192.168.10.21', 'Ubuntu 24.04', 'CyberLab', 'active'),
    ('lab-pc-02', '192.168.10.22', 'Debian 12', 'CyberLab', 'active'),
    ('web-lab', '192.168.10.50', 'Ubuntu Server', 'CyberLab', 'audit_due')
ON CONFLICT (hostname) DO NOTHING;

INSERT INTO alerts (title, severity, source_ip, description)
VALUES
    ('Possible SSH brute-force activity', 'high', '203.0.113.14', 'Repeated failed SSH password attempts detected.'),
    ('Missing Content-Security-Policy', 'medium', NULL, 'Internal web service should define a CSP header.');
