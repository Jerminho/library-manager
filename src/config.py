import configparser
from pathlib import Path


class ConfigError(Exception):
    """Fout bij het inlezen van de configuratie."""


def load_config(config_path: str = "config.ini") -> dict[str, Path]:
    """Laad de applicatie-instellingen uit config.ini."""
    path = Path(config_path)
    if not path.exists():
        raise ConfigError(
            f"Configuratiebestand '{config_path}' niet gevonden. "
            "Kopieer 'config.example.ini' naar 'config.ini' en pas de paden aan."
        )

    parser = configparser.ConfigParser()
    parser.read(path, encoding="utf-8")

    try:
        db_path = Path(parser["DATABASE"]["db_path"])
        export_dir = Path(parser["EXPORT"]["export_dir"])
    except KeyError as exc:
        raise ConfigError(f"Ontbrekende instelling in {config_path}: {exc}") from exc

    return {
        "db_path": db_path,
        "export_dir": export_dir,
    }