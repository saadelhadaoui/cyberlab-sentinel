INSERT INTO machines (hostname, ip_address, operating_system, owner, status)
VALUES
    ('lab-pc-01', '192.168.10.21', 'Ubuntu 24.04', 'CyberLab', 'active'),
    ('lab-pc-02', '192.168.10.22', 'Debian 12', 'CyberLab', 'active'),
    ('web-lab', '192.168.10.50', 'Ubuntu Server', 'CyberLab', 'audit_due')
ON CONFLICT (hostname) DO NOTHING;
