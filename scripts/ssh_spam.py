#!/usr/bin/env python3
"""Trigger CyberLab Sentinel's ssh_brute_force rule against an authorized lab VM.

Fires N failed SSH auths at a target, each producing one 'Failed password' line
in Kali's /var/log/auth.log. The collector cycles once per 10 s, then Sentinel's
threshold rule (6 events / 300 s / same source IP) creates a `high` alert.

Only run against machines you own and are authorized to test.

Install:   pip install paramiko
Usage:     python ssh_spam.py --host 127.0.0.1 --port 2222 --user sentineltest --attempts 8
"""
from __future__ import annotations
import argparse, socket, time
import paramiko


def spam(host: str, port: int, user: str, attempts: int, delay: float) -> None:
    for i in range(1, attempts + 1):
        c = paramiko.SSHClient()
        c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            c.connect(
                hostname=host, port=port, username=user,
                password=f"wrong-password-{i}",
                timeout=5, banner_timeout=5,
                allow_agent=False, look_for_keys=False,
            )
            print(f"[{i}/{attempts}] UNEXPECTED SUCCESS — user/password happens to be valid")
        except paramiko.AuthenticationException:
            print(f"[{i}/{attempts}] Failed password (expected)")
        except (socket.error, paramiko.SSHException) as exc:
            print(f"[{i}/{attempts}] transport error: {exc}")
        finally:
            c.close()
        time.sleep(delay)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=2222)
    p.add_argument("--user", default="sentineltest")
    p.add_argument("--attempts", type=int, default=8, help=">=7 to cross the 6/300s threshold")
    p.add_argument("--delay", type=float, default=0.5)
    args = p.parse_args()
    spam(args.host, args.port, args.user, args.attempts, args.delay)