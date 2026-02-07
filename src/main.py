"""Application entry point for the Todo Console App."""

from src.cli.menu import run_menu


def main() -> None:
    """Main entry point for the application."""
    run_menu()


if __name__ == "__main__":
    main()
