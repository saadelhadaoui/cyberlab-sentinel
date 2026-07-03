def get_machine_inventory() -> list[dict]:
    return [
        {"hostname": "lab-pc-01", "ip_address": "192.168.10.21", "status": "active"},
        {"hostname": "lab-pc-02", "ip_address": "192.168.10.22", "status": "active"},
    ]
