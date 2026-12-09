from src.exporter import ReportExporter
from src.services import LibraryService, LibraryServiceError


class BackToMenuException(Exception):
    """Wordt opgeworpen wanneer de gebruiker 'q' invoert om terug te keren naar het hoofdmenu."""


class LibraryCLI:
    """Interactieve command-line interface voor het beheren van de bibliotheek."""

    def __init__(self, service: LibraryService, exporter: ReportExporter) -> None:
        self.service = service
        self.exporter = exporter

    def run(self) -> None:
        """Start de hoofdloop van de terminal-applicatie."""
        print("=" * 60)
        print("   WELKOM BIJ LIBRARY MANAGER CLI")
        print("   (Tip: typ op elk moment 'q' in een submenu om terug te keren)")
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
            except BackToMenuException:
                print("\n[<-] Teruggekeerd naar het hoofdmenu.")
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
        self._wait_for_menu()

    def _handle_search_books(self) -> None:
        keyword = self._prompt("Geef een zoekterm in (titel, genre of auteur) [q = terug]: ").strip()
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
        self._wait_for_menu()

    def _handle_add_author(self) -> None:
        print("\n--- NIEUWE AUTEUR (typ 'q' om te annuleren) ---")
        name = self._prompt("Naam van de auteur: ")
        nationality = self._prompt("Nationaliteit (optioneel, druk Enter om over te slaan): ")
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
        self._wait_for_menu()

    def _handle_add_book(self) -> None:
        authors = self.service.get_all_authors()
        if not authors:
            print("\n[!] Voeg eerst minstens één auteur toe (optie 3) voordat je een boek aanmaakt.")
            return

        print("\n--- NIEUW BOEK TOEVOEGEN (typ 'q' om te annuleren) ---")
        print("Beschikbare auteurs:")
        for author in authors:
            print(f"  {author}")

        author_id = self._prompt_positive_int("\nKies het ID van de auteur [q = terug]: ")
        if not any(a.id == author_id for a in authors):
            print(f"\n[!] Auteur met ID {author_id} bestaat niet.")
            return

        title = self._prompt("Titel van het boek [q = terug]: ")
        genre = self._prompt("Genre [q = terug]: ")
        isbn = self._prompt("ISBN (optioneel, druk Enter om over te slaan) [q = terug]: ")

        book = self.service.add_book(
            title=title,
            genre=genre,
            author_id=author_id,
            isbn=isbn or None,
        )
        print(f"\n[OK] Boek toegevoegd met ID {book.id}: '{book.title}'")

    def _handle_borrow_book(self) -> None:
        available_books = [b for b in self.service.get_all_books() if not b.is_borrowed]
        if not available_books:
            print("\n[!] Er zijn momenteel geen beschikbare boeken om uit te lenen.")
            return

        print("\n--- BESCHIKBARE BOEKEN ---")
        for book in available_books:
            print(f"  {book}")

        book_id = self._prompt_positive_int("\nGeef het ID van het boek dat je wilt uitlenen [q = terug]: ")
        if not any(b.id == book_id for b in available_books):
            print(f"\n[!] Boek met ID {book_id} is niet beschikbaar of bestaat niet.")
            return

        borrower = self._prompt("Naam van de lener [q = terug]: ")
        self.service.borrow_book(book_id=book_id, borrower_name=borrower)
        print(f"\n[OK] Boek (ID {book_id}) is uitgeleend aan {borrower.strip()}.")

    def _handle_return_book(self) -> None:
        borrowed_books = [b for b in self.service.get_all_books() if b.is_borrowed]
        if not borrowed_books:
            print("\n[!] Er zijn momenteel geen uitgeleende boeken om terug te brengen.")
            return

        print("\n--- UITGELEENDE BOEKEN ---")
        for book in borrowed_books:
            print(f"  {book}")

        book_id = self._prompt_positive_int("\nGeef het ID van het boek dat wordt teruggebracht [q = terug]: ")
        if not any(b.id == book_id for b in borrowed_books):
            print(f"\n[!] Boek met ID {book_id} staat niet als uitgeleend geregistreerd.")
            return

        self.service.return_book(book_id=book_id)
        print(f"\n[OK] Boek (ID {book_id}) is opnieuw beschikbaar.")

    def _handle_delete_book(self) -> None:
        books = self.service.get_all_books()
        if not books:
            print("\n[!] Er staan nog geen boeken in de database om te verwijderen.")
            return

        print(f"\n--- BOEKENOVERZICHT ({len(books)} gevonden) ---")
        for book in books:
            print(f"  {book}")

        book_id = self._prompt_positive_int("\nGeef het ID van het boek dat je wilt verwijderen [q = terug]: ")
        if not any(b.id == book_id for b in books):
            print(f"\n[!] Boek met ID {book_id} bestaat niet.")
            return

        confirm = self._prompt(
            f"Ben je zeker dat je boek ID {book_id} wilt verwijderen? (j/n) [q = terug]: "
        ).strip().lower()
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
        print("  q. Terug naar hoofdmenu")
        fmt = self._prompt("Keuze (1-2 of q): ").strip()

        if fmt == "1":
            path = self.exporter.export_to_csv(books)
            print(f"\n[OK] CSV-rapport succesvol opgeslagen op: {path}")
        elif fmt == "2":
            path = self.exporter.export_to_excel(books)
            print(f"\n[OK] Excel-rapport succesvol opgeslagen op: {path}")
        else:
            print("\n[!] Ongeldige keuze. Export geannuleerd.")

    @staticmethod
    def _prompt(prompt_text: str) -> str:
        """Vraag gebruikersinvoer op en keer direct terug naar het hoofdmenu bij 'q'."""
        raw = input(prompt_text)
        if raw.strip().lower() == "q":
            raise BackToMenuException()
        return raw

    @classmethod
    def _prompt_positive_int(cls, prompt_text: str) -> int:
        raw = cls._prompt(prompt_text).strip()
        try:
            value = int(raw)
        except ValueError as exc:
            raise ValueError(f"'{raw}' is geen geldig geheel getal.") from exc
        if value <= 0:
            raise ValueError("Het ID moet een positief getal groter dan 0 zijn.")
        return value

    @staticmethod
    def _wait_for_menu() -> None:
        """Pauzeer na een overzicht zodat de gebruiker het resultaat rustig kan lezen."""
        input("\nDruk op Enter (of 'q') om terug te keren naar het hoofdmenu...")