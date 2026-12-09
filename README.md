# Library Manager CLI

Een modulaire command-line applicatie in Python voor het beheren van een boekencollectie, auteurs en uitleningen met behulp van een relationele SQLite-database.

## Doel van de applicatie
Het bijhouden van een persoonlijke of kleinschalige boekencollectie (inclusief wie welk boek heeft geleend) wordt al snel onoverzichtelijk in losse lijstjes. **Library Manager CLI** biedt een snelle terminal-interface om boeken en auteurs gestructureerd op te slaan, op te zoeken, uit te lenen, terug te brengen en te exporteren naar CSV of Excel.

## Gerealiseerde functionaliteiten
- **Auteursbeheer:** Nieuwe auteurs toevoegen (met optionele nationaliteit) en een gesorteerd overzicht bekijken.
- **Boekenbeheer (CRUD):** Boeken toevoegen gekoppeld aan een auteur, volledige collectie weergeven en boeken verwijderen.
- **Zoekfunctie:** Snel zoeken op titel, genre of naam van de auteur.
- **Uitleenadministratie:** Boeken markeren als uitgeleend (inclusief naam van de lener) en opnieuw als beschikbaar registreren bij teruggave.
- **Rapportage:** Exporteren van het volledige boekenoverzicht naar een **CSV-bestand** (`.csv`) of opgemaakt **Excel-bestand** (`.xlsx`).
- **Gebruiksvriendelijke navigatie:** In elk submenu kun je op elk moment `q` invoeren om direct terug te keren naar het hoofdmenu.
- **Voorbeelddata:** Meegeleverd `seed_db.py`-script om de database direct te vullen met realistische testgegevens.

## Projectstructuur
```text
library-manager/
├── data/                   # Lokale SQLite-database (niet in Git)
├── exports/                # Gegenereerde CSV- en Excel-rapporten (niet in Git)
├── src/                    # Applicatiepackage
│   ├── __init__.py
│   ├── config.py           # Inlezen en valideren van config.ini
│   ├── database.py         # SQLite-connectie en tabeldefinities (authors & books)
│   ├── models.py           # Domeinklassen (Author & Book)
│   ├── services.py         # Business logic en SQL-operaties
│   ├── exporter.py         # CSV- en Excel-rapportgeneratie
│   └── cli.py              # Interactief terminalmenu
├── config.example.ini      # Voorbeeld van het instellingenbestand
├── main.py                 # Startpunt van de applicatie
├── seed_db.py              # Script om voorbeeldgegevens in de database te plaatsen
├── requirements.txt        # Benodigde Python-packages
└── README.md               # Documentatie
```

## Installatie & Ingebruikname

### 1. Repository klonen
```bash
git clone [https://github.com/Jerminho/library-manager.git](https://github.com/Jerminho/library-manager.git)
cd library-manager
```

### 2. Virtual environment aanmaken en activeren
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Dependencies installeren
```bash
pip install -r requirements.txt
```

### 4. Configuratiebestand en database instellen
Kopieer `config.example.ini` naar `config.ini` in de hoofdmap van het project:
```powershell
copy config.example.ini config.ini
```

Inhoud van `config.ini`:
```ini
[DATABASE]
db_path = data/library.db

[EXPORT]
export_dir = exports
```

- **Voorbeelddatabase plaatsen:** Plaats het meegeleverde bestand `library.db` in de map `data/` (zodat het pad overeenkomt met `db_path = data/library.db` in `config.ini`).
- **Of zelf testdata genereren:** Voer `python seed_db.py` uit om automatisch een nieuwe database met voorbeeldgegevens aan te maken op het geconfigureerde pad.

### 5. Applicatie starten
```bash
python main.py
```

*Tip tijdens gebruik: typ op elk moment `q` tijdens een invoer in een submenu om de actie te annuleren en terug te keren naar het hoofdmenu.*