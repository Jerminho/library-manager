from src.exporter import ReportExporter
from src.services import LibraryService, LibraryServiceError


class LibraryCLI:
    """Interactieve command-line interface voor het beheren van de bibliotheek."""

    def __init__(self, service: LibraryService, exporter: ReportExporter) -> None:
        self.service = service
        self.exporter = exporter

    def run(self) -> None:
        """Start de hoofdloop van de terminal-applicatie."""
        print("=" * 60)
        print("   WELKOM BIJ LIBRARY MANAGER CLI")
        print("=" * 60)

        while True:
            self._print_menu()
            choice = input("\nMaak een keuze (0-9): ").strip()

            try:
                if choice == "1":
                    self._handle_list_books()
                elif choice == "2":
                    self._handle_search_books()
                elif choice == "3":
                    self._handle_add_author()
                elif choice == "4":
                    self._handle_list_authors()
                elif choice == "5":
                    self._handle_add_book()
                elif choice == "6":
                    self._handle_borrow_book()
                elif choice == "7":
                    self._handle_return_book()
                elif choice == "8":
                    self._handle_delete_book()
                elif choice == "9":
                    self._handle_export_report()
                elif choice == "0":
                    print("\nApplicatie afgesloten. Tot ziens!")
                    break
                else:
                    print("\n[!] Ongeldige keuze. Kies een nummer van 0 t.e.m. 9.")
            except (ValueError, LibraryServiceError) as exc:
                print(f"\n[FOUT] {exc}")

    @staticmethod
    def _print_menu() -> None:
        print("\n" + "-" * 60)
        print("HOOFDMENU:")
        print("  1. Alle boeken tonen")
        print("  2. Boeken zoeken (titel, genre of auteur)")
        print("  3. Nieuwe auteur toevoegen")
        print("  4. Alle auteurs tonen")
        print("  5. Nieuw boek toevoegen")
        print("  6. Boek uitlenen")
        print("  7. Boek terugbrengen")
        print("  8. Boek verwijderen")
        print("  9. Rapport exporteren (CSV of Excel)")
        print("  0. Afsluiten")
        print("-" * 60)

    def _handle_list_books(self) -> None:
        books = self.service.get_all_books()
        if not books:
            print("\nEr staan nog geen boeken in de database.")
            return
        print(f"\n--- BOEKENOVERZICHT ({len(books)} gevonden) ---")
        for book in books:
            print(f"  {book}")

    def _handle_search_books(self) -> None:
        keyword = input("Geef een zoekterm in (titel, genre of auteur): ").strip()
        if not keyword:
            print("\n[!] Zoekterm mag niet leeg zijn.")
            return
        books = self.service.search_books(keyword)
        if not books:
            print(f"\nGeen boeken gevonden voor '{keyword}'.")
            return
        print(f"\n--- ZOEKRESULTATEN VOOR '{keyword}' ({len(books)} gevonden) ---")
        for book in books:
            print(f"  {book}")

    def _handle_add_author(self) -> None:
        name = input("Naam van de auteur: ")
        nationality = input("Nationaliteit (optioneel, druk Enter om over te slaan): ")
        author = self.service.add_author(name=name, nationality=nationality or None)
        print(f"\n[OK] Auteur toegevoegd: {author}")

    def _handle_list_authors(self) -> None:
        authors = self.service.get_all_authors()
        if not authors:
            print("\nEr staan nog geen auteurs in de database.")
            return
        print(f"\n--- AUTEURSOVERZICHT ({len(authors)} gevonden) ---")
        for author in authors:
            print(f"  {author}")

    def _handle_add_book(self) -> None:
        authors = self.service.get_all_authors()
        if not authors:
            print("\n[!] Voeg eerst minstens één auteur toe (optie 3) voordat je een boek aanmaakt.")
            return

        print("\nBeschikbare auteurs:")
        for author in authors:
            print(f"  {author}")

        author_id = self._prompt_int("\nKies het ID van de auteur: ")
        title = input("Titel van het boek: ")
        genre = input("Genre: ")
        isbn = input("ISBN (optioneel, druk Enter om over te slaan): ")

        book = self.service.add_book(
            title=title,
            genre=genre,
            author_id=author_id,
            isbn=isbn or None,
        )
        print(f"\n[OK] Boek toegevoegd met ID {book.id}: '{book.title}'")

    def _handle_borrow_book(self) -> None:
        self._handle_list_books()
        book_id = self._prompt_int("\nGeef het ID van het boek dat je wilt uitlenen: ")
        borrower = input("Naam van de lener: ")
        self.service.borrow_book(book_id=book_id, borrower_name=borrower)
        print(f"\n[OK] Boek (ID {book_id}) is uitgeleend aan {borrower.strip()}.")

    def _handle_return_book(self) -> None:
        self._handle_list_books()
        book_id = self._prompt_int("\nGeef het ID van het boek dat wordt teruggebracht: ")
        self.service.return_book(book_id=book_id)
        print(f"\n[OK] Boek (ID {book_id}) is opnieuw beschikbaar.")

    def _handle_delete_book(self) -> None:
        self._handle_list_books()
        book_id = self._prompt_int("\nGeef het ID van het boek dat je wilt verwijderen: ")
        confirm = input(f"Ben je zeker dat je boek ID {book_id} wilt verwijderen? (j/n): ").strip().lower()
        if confirm == "j":
            self.service.delete_book(book_id=book_id)
            print(f"\n[OK] Boek (ID {book_id}) werd verwijderd.")
        else:
            print("\nVerwijderen geannuleerd.")

    def _handle_export_report(self) -> None:
        books = self.service.get_all_books()
        if not books:
            print("\n[!] Er zijn geen boeken om te exporteren.")
            return

        print("\nKies het bestandsformaat:")
        print("  1. CSV (.csv)")
        print("  2. Excel (.xlsx)")
        fmt = input("Keuze (1-2): ").strip()

        if fmt == "1":
            path = self.exporter.export_to_csv(books)
            print(f"\n[OK] CSV-rapport succesvol opgeslagen op: {path}")
        elif fmt == "2":
            path = self.exporter.export_to_excel(books)
            print(f"\n[OK] Excel-rapport succesvol opgeslagen op: {path}")
        else:
            print("\n[!] Ongeldige keuze. Export geannuleerd.")

    @staticmethod
    def _prompt_int(prompt_text: str) -> int:
        raw = input(prompt_text).strip()
        try:
            return int(raw)
        except ValueError as exc:
            raise ValueError(f"'{raw}' is geen geldig geheel getal.") from exc