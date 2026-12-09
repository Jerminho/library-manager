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
        raw_db_path = parser["DATABASE"]["db_path"].strip()
        raw_export_dir = parser["EXPORT"]["export_dir"].strip()
    except KeyError as exc:
        raise ConfigError(f"Ontbrekende instelling in {config_path}: {exc}") from exc

    if not raw_db_path or not raw_export_dir:
        raise ConfigError(
            f"De instellingen 'db_path' en 'export_dir' in '{config_path}' mogen niet leeg zijn."
        )

    return {
        "db_path": Path(raw_db_path),
        "export_dir": Path(raw_export_dir),
    }