from src.config import load_config
from src.database import DatabaseManager
from src.services import LibraryService, LibraryServiceError


def seed() -> None:
    """Vul de SQLite-database met realistische voorbeeldgegevens."""
    config = load_config("config.ini")
    db_manager = DatabaseManager(config["db_path"])
    service = LibraryService(db_manager)

    sample_authors = [
        ("George Orwell", "Brits"),
        ("Robert C. Martin", "Amerikaans"),
        ("Yuval Noah Harari", "Israëlisch"),
        ("Frank Herbert", "Amerikaans"),
    ]

    created_authors = {}
    for name, nationality in sample_authors:
        try:
            author = service.add_author(name=name, nationality=nationality)
            created_authors[name] = author.id
        except LibraryServiceError:
            # Auteur bestaat al, haal bestaand ID op
            existing = next(a for a in service.get_all_authors() if a.name == name)
            created_authors[name] = existing.id

    sample_books = [
        ("1984", "Dystopie", created_authors["George Orwell"], "9780451524935"),
        ("Animal Farm", "Politieke satire", created_authors["George Orwell"], "9780451526342"),
        ("Clean Code", "Software Engineering", created_authors["Robert C. Martin"], "9780132350884"),
        ("The Clean Coder", "Software Engineering", created_authors["Robert C. Martin"], "9780137081073"),
        ("Sapiens", "Geschiedenis", created_authors["Yuval Noah Harari"], "9780062316097"),
        ("Dune", "Sciencefiction", created_authors["Frank Herbert"], "9780441172719"),
    ]

    for title, genre, author_id, isbn in sample_books:
        try:
            service.add_book(title=title, genre=genre, author_id=author_id, isbn=isbn)
        except LibraryServiceError:
            pass

    # Markeer 1 boek als uitgeleend als voorbeeldstatus
    books = service.get_all_books()
    for book in books:
        if book.title == "Clean Code" and not book.is_borrowed and book.id is not None:
            service.borrow_book(book_id=book.id, borrower_name="Jan Janssens")

    print(f"[OK] Voorbeelddatabase succesvol gevuld op: {config['db_path']}")


if __name__ == "__main__":
    seed()