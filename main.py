import sys
from src.cli import LibraryCLI
from src.config import ConfigError, load_config
from src.database import DatabaseManager
from src.exporter import ReportExporter
from src.services import LibraryService


def main() -> None:
    """Startpunt van de Library Manager CLI applicatie."""
    try:
        config = load_config("config.ini")
    except ConfigError as exc:
        print(f"[CONFIGURATIEFOUT] {exc}")
        sys.exit(1)

    db_manager = DatabaseManager(config["db_path"])
    service = LibraryService(db_manager)
    exporter = ReportExporter(config["export_dir"])

    app = LibraryCLI(service=service, exporter=exporter)
    try:
        app.run()
    except (KeyboardInterrupt, EOFError):
        print("\n\nApplicatie onderbroken door gebruiker. Tot ziens!")
        sys.exit(0)


if __name__ == "__main__":
    main()