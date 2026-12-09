import csv
from datetime import datetime
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font
from src.models import Book


class ReportExporter:
    """Genereert CSV- en Excel-rapporten van de boekencollectie."""

    def __init__(self, export_dir: Path) -> None:
        self.export_dir = export_dir
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def export_to_csv(self, books: list[Book], prefix: str = "library_report") -> Path:
        """Exporteer een lijst met boeken naar een CSV-bestand."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = self.export_dir / f"{prefix}_{timestamp}.csv"

        headers = ["ID", "Titel", "Auteur", "Genre", "ISBN", "Status", "Uitgeleend aan"]

        with open(file_path, mode="w", newline="", encoding="utf-8-sig") as csv_file:
            writer = csv.writer(csv_file, delimiter=";")
            writer.writerow(headers)
            for book in books:
                writer.writerow([
                    book.id,
                    book.title,
                    book.author_name or f"ID {book.author_id}",
                    book.genre,
                    book.isbn or "-",
                    "Uitgeleend" if book.is_borrowed else "Beschikbaar",
                    book.borrower_name or "-",
                ])

        return file_path

    def export_to_excel(self, books: list[Book], prefix: str = "library_report") -> Path:
        """Exporteer een lijst met boeken naar een opgemaakt Excel-bestand (.xlsx)."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = self.export_dir / f"{prefix}_{timestamp}.xlsx"

        wb = Workbook()
        ws = wb.active
        ws.title = "Boekencollectie"

        headers = ["ID", "Titel", "Auteur", "Genre", "ISBN", "Status", "Uitgeleend aan"]
        ws.append(headers)

        # Maak de kolomkoppen vetgedrukt
        for cell in ws[1]:
            cell.font = Font(bold=True)

        for book in books:
            ws.append([
                book.id,
                book.title,
                book.author_name or f"ID {book.author_id}",
                book.genre,
                book.isbn or "-",
                "Uitgeleend" if book.is_borrowed else "Beschikbaar",
                book.borrower_name or "-",
            ])

        # Pas kolombreedtes automatisch aan voor betere leesbaarheid
        for column in ws.columns:
            max_length = max(len(str(cell.value or "")) for cell in column)
            col_letter = column[0].column_letter
            ws.column_dimensions[col_letter].width = max_length + 4

        wb.save(file_path)
        return file_path