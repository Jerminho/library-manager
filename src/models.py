from dataclasses import dataclass


@dataclass
class Author:
    """Domeinklasse die een auteur in de bibliotheek representeert."""

    name: str
    nationality: str | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("De naam van een auteur mag niet leeg zijn.")
        if self.nationality:
            self.nationality = self.nationality.strip()

    def __str__(self) -> str:
        nat = f" ({self.nationality})" if self.nationality else ""
        return f"[{self.id}] {self.name}{nat}"


@dataclass
class Book:
    """Domeinklasse die een boek in de bibliotheek representeert."""

    title: str
    genre: str
    author_id: int
    isbn: str | None = None
    is_borrowed: bool = False
    borrower_name: str | None = None
    author_name: str | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        self.genre = self.genre.strip()
        if not self.title:
            raise ValueError("De titel van een boek mag niet leeg zijn.")
        if not self.genre:
            raise ValueError("Het genre van een boek mag niet leeg zijn.")
        if self.isbn:
            self.isbn = self.isbn.strip()
        if self.borrower_name:
            self.borrower_name = self.borrower_name.strip()

    @property
    def status_label(self) -> str:
        if self.is_borrowed:
            borrower = self.borrower_name or "Onbekend"
            return f"Uitgeleend aan {borrower}"
        return "Beschikbaar"

    def __str__(self) -> str:
        author_display = self.author_name if self.author_name else f"Auteur ID {self.author_id}"
        isbn_display = f" | ISBN: {self.isbn}" if self.isbn else ""
        return (
            f"[{self.id}] '{self.title}' - {author_display} "
            f"({self.genre}{isbn_display}) -> {self.status_label}"
        )