from app.services.bootstrap_admin import ensure_bootstrap_admin


def main() -> None:
    ensure_bootstrap_admin()


if __name__ == "__main__":
    main()
