import sqlite3
from pathlib import Path


class DatabaseManager:
    """Beheert de SQLite-connectie en het aanmaken van de tabellen."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_tables()

    def get_connection(self) -> sqlite3.Connection:
        """Maak een nieuwe databaseconnectie met foreign keys ingeschakeld."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _initialize_tables(self) -> None:
        """Maak de tabellen 'authors' en 'books' aan indien ze nog niet bestaan."""
        create_authors_sql = """
        CREATE TABLE IF NOT EXISTS authors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            nationality TEXT
        );
        """

        create_books_sql = """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            isbn TEXT UNIQUE,
            genre TEXT NOT NULL,
            is_borrowed INTEGER NOT NULL DEFAULT 0,
            borrower_name TEXT,
            author_id INTEGER NOT NULL,
            FOREIGN KEY (author_id) REFERENCES authors (id) ON DELETE RESTRICT
        );
        """

        with self.get_connection() as conn:
            conn.execute(create_authors_sql)
            conn.execute(create_books_sql)
            conn.commit()