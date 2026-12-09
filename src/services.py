import sqlite3
from src.database import DatabaseManager
from src.models import Author, Book


class LibraryServiceError(Exception):
    """Fout bij het uitvoeren van een bibliotheekbewerking."""


class LibraryService:
    """Service-laag voor alle CRUD-operaties op auteurs en boeken."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self.db_manager = db_manager

    # --- AUTEURS (CREATE & READ) ---

    def add_author(self, name: str, nationality: str | None = None) -> Author:
        """Voeg een nieuwe auteur toe en geef het Author-object terug."""
        author = Author(name=name, nationality=nationality)
        sql = "INSERT INTO authors (name, nationality) VALUES (?, ?);"
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute(sql, (author.name, author.nationality))
                conn.commit()
                author.id = cursor.lastrowid
                return author
        except sqlite3.IntegrityError as exc:
            raise LibraryServiceError(f"Auteur '{author.name}' bestaat al.") from exc

    def get_all_authors(self) -> list[Author]:
        """Haal alle auteurs op gesorteerd op naam."""
        sql = "SELECT id, name, nationality FROM authors ORDER BY name ASC;"
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(sql).fetchall()
        return [
            Author(id=row["id"], name=row["name"], nationality=row["nationality"])
            for row in rows
        ]

    # --- BOEKEN (CREATE, READ, UPDATE, DELETE) ---

    def add_book(
        self,
        title: str,
        genre: str,
        author_id: int,
        isbn: str | None = None,
    ) -> Book:
        """Voeg een nieuw boek toe gekoppeld aan een bestaande auteur."""
        book = Book(title=title, genre=genre, author_id=author_id, isbn=isbn or None)
        sql = """
        INSERT INTO books (title, isbn, genre, is_borrowed, borrower_name, author_id)
        VALUES (?, ?, ?, ?, ?, ?);
        """
        try:
            with self.db_manager.get_connection() as conn:
                author_exists = conn.execute(
                    "SELECT 1 FROM authors WHERE id = ?;", (book.author_id,)
                ).fetchone()
                if author_exists is None:
                    raise LibraryServiceError(f"Auteur met ID {book.author_id} bestaat niet.")

                cursor = conn.execute(
                    sql,
                    (book.title, book.isbn, book.genre, 0, None, book.author_id),
                )
                conn.commit()
                book.id = cursor.lastrowid
                return book
        except sqlite3.IntegrityError as exc:
            raise LibraryServiceError(
                f"Er bestaat al een boek met ISBN '{book.isbn}'."
            ) from exc

    def get_all_books(self) -> list[Book]:
        """Haal alle boeken op inclusief de naam van de auteur via een JOIN."""
        sql = """
        SELECT b.id, b.title, b.isbn, b.genre, b.is_borrowed, b.borrower_name,
               b.author_id, a.name AS author_name
        FROM books b
        JOIN authors a ON b.author_id = a.id
        ORDER BY b.title ASC;
        """
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(sql).fetchall()
        return [self._row_to_book(row) for row in rows]

    def search_books(self, keyword: str) -> list[Book]:
        """Zoek boeken op titel, genre of naam van de auteur."""
        term = f"%{keyword.strip()}%"
        sql = """
        SELECT b.id, b.title, b.isbn, b.genre, b.is_borrowed, b.borrower_name,
               b.author_id, a.name AS author_name
        FROM books b
        JOIN authors a ON b.author_id = a.id
        WHERE b.title LIKE ? OR b.genre LIKE ? OR a.name LIKE ?
        ORDER BY b.title ASC;
        """
        with self.db_manager.get_connection() as conn:
            rows = conn.execute(sql, (term, term, term)).fetchall()
        return [self._row_to_book(row) for row in rows]

    def borrow_book(self, book_id: int, borrower_name: str) -> None:
        """Markeer een beschikbaar boek als uitgeleend."""
        borrower = borrower_name.strip()
        if not borrower:
            raise LibraryServiceError("Naam van de lener mag niet leeg zijn.")

        with self.db_manager.get_connection() as conn:
            row = conn.execute(
                "SELECT is_borrowed FROM books WHERE id = ?;", (book_id,)
            ).fetchone()
            if row is None:
                raise LibraryServiceError(f"Boek met ID {book_id} niet gevonden.")
            if row["is_borrowed"]:
                raise LibraryServiceError(f"Boek met ID {book_id} is al uitgeleend.")

            conn.execute(
                "UPDATE books SET is_borrowed = 1, borrower_name = ? WHERE id = ?;",
                (borrower, book_id),
            )
            conn.commit()

    def return_book(self, book_id: int) -> None:
        """Registreer een uitgeleend boek opnieuw als beschikbaar."""
        with self.db_manager.get_connection() as conn:
            row = conn.execute(
                "SELECT is_borrowed FROM books WHERE id = ?;", (book_id,)
            ).fetchone()
            if row is None:
                raise LibraryServiceError(f"Boek met ID {book_id} niet gevonden.")
            if not row["is_borrowed"]:
                raise LibraryServiceError(f"Boek met ID {book_id} was niet uitgeleend.")

            conn.execute(
                "UPDATE books SET is_borrowed = 0, borrower_name = NULL WHERE id = ?;",
                (book_id,),
            )
            conn.commit()

    def delete_book(self, book_id: int) -> None:
        """Verwijder een boek uit de database."""
        with self.db_manager.get_connection() as conn:
            cursor = conn.execute("DELETE FROM books WHERE id = ?;", (book_id,))
            conn.commit()
            if cursor.rowcount == 0:
                raise LibraryServiceError(f"Boek met ID {book_id} niet gevonden.")

    @staticmethod
    def _row_to_book(row: sqlite3.Row) -> Book:
        return Book(
            id=row["id"],
            title=row["title"],
            isbn=row["isbn"],
            genre=row["genre"],
            is_borrowed=bool(row["is_borrowed"]),
            borrower_name=row["borrower_name"],
            author_id=row["author_id"],
            author_name=row["author_name"],
        )