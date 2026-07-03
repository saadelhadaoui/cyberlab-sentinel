from pathlib import Path


SAMPLE = """Jan 10 10:01:01 lab-pc-01 sshd[2201]: Failed password for root from 203.0.113.14 port 42001 ssh2
Jan 10 10:01:05 lab-pc-01 sshd[2202]: Failed password for root from 203.0.113.14 port 42002 ssh2
Jan 10 10:01:09 lab-pc-01 sshd[2203]: Invalid user test from 198.51.100.8 port 42003
"""


def main() -> None:
    output = Path("sample_logs/generated_auth.log")
    output.parent.mkdir(exist_ok=True)
    output.write_text(SAMPLE, encoding="utf-8")
    print(f"Generated {output}")


if __name__ == "__main__":
    main()
