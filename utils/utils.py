import sqlite3
from pathlib import Path

import requests
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

_CHINOOK_SQL_CACHE: str | None = None
_CHINOOK_CACHE_FILE = Path(__file__).resolve().parent / ".chinook_cache.sql"

_MINIMAL_FALLBACK_SQL = """
CREATE TABLE Artist (ArtistId INTEGER PRIMARY KEY, Name TEXT);
CREATE TABLE Album (AlbumId INTEGER PRIMARY KEY, Title TEXT, ArtistId INTEGER);
CREATE TABLE Genre (GenreId INTEGER PRIMARY KEY, Name TEXT);
CREATE TABLE Track (TrackId INTEGER PRIMARY KEY, Name TEXT, AlbumId INTEGER, GenreId INTEGER, UnitPrice REAL);
CREATE TABLE Employee (EmployeeId INTEGER PRIMARY KEY, FirstName TEXT, LastName TEXT, Title TEXT, Email TEXT);
CREATE TABLE Customer (CustomerId INTEGER PRIMARY KEY, FirstName TEXT, LastName TEXT, Email TEXT, Phone TEXT, SupportRepId INTEGER);
CREATE TABLE Invoice (InvoiceId INTEGER PRIMARY KEY, CustomerId INTEGER, InvoiceDate TEXT, Total REAL);
CREATE TABLE InvoiceLine (InvoiceLineId INTEGER PRIMARY KEY, InvoiceId INTEGER, TrackId INTEGER, UnitPrice REAL, Quantity INTEGER);
INSERT INTO Artist VALUES (1, 'AC/DC'), (2, 'Queen'), (3, 'Miles Davis');
INSERT INTO Album VALUES (1, 'Back in Black', 1), (2, 'A Night at the Opera', 2), (3, 'Kind of Blue', 3);
INSERT INTO Genre VALUES (1, 'Rock'), (2, 'Jazz');
INSERT INTO Track VALUES (1, 'Back in Black', 1, 1, 0.99), (2, 'Bohemian Rhapsody', 2, 1, 0.99), (3, 'So What', 3, 2, 0.99);
INSERT INTO Employee VALUES (3, 'Jane', 'Peacock', 'Sales Support Agent', 'jane@chinookcorp.com');
INSERT INTO Customer VALUES (1, 'Luís', 'Gonçalves', 'luisg@embraer.com.br', '+55 (12) 3923-5555', 3);
INSERT INTO Invoice VALUES (1, 1, '2024-01-15 00:00:00', 1.98);
INSERT INTO InvoiceLine VALUES (1, 1, 1, 0.99, 1), (2, 1, 2, 0.99, 1);
"""


def _load_chinook_sql() -> str:
    global _CHINOOK_SQL_CACHE
    if _CHINOOK_SQL_CACHE:
        return _CHINOOK_SQL_CACHE
    if _CHINOOK_CACHE_FILE.exists():
        text = _CHINOOK_CACHE_FILE.read_text(encoding="utf-8", errors="ignore")
        if "CREATE TABLE" in text:
            _CHINOOK_SQL_CACHE = text
            return text
    url = "https://raw.githubusercontent.com/lerocha/chinook-database/master/ChinookDatabase/DataSources/Chinook_Sqlite.sql"
    try:
        response = requests.get(url, timeout=15)
        if response.ok and "CREATE TABLE" in response.text:
            _CHINOOK_SQL_CACHE = response.text
            try:
                _CHINOOK_CACHE_FILE.write_text(response.text, encoding="utf-8")
            except Exception:
                pass
            return _CHINOOK_SQL_CACHE
    except Exception:
        pass
    _CHINOOK_SQL_CACHE = _MINIMAL_FALLBACK_SQL
    return _CHINOOK_SQL_CACHE


def show_graph(graph, xray=False):
    """Display a LangGraph mermaid diagram with ASCII fallback.

    Args:
        graph: The LangGraph object that has a get_graph() method
        xray: Whether to show the internal structure of the graph
    """
    from IPython.display import Image

    try:
        return Image(graph.get_graph(xray=xray).draw_mermaid_png())
    except Exception as e:
        print(f"Image rendering failed: {e}")
        print("\nShowing ASCII diagram instead:\n")
        ascii_diagram = graph.get_graph(xray=xray).draw_ascii()
        print(ascii_diagram)
        return None


def get_engine_for_chinook_db():
    """Load cached Chinook SQL script, populate in-memory SQLite DB, return engine."""
    sql_script = _load_chinook_sql()
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.executescript(sql_script)
    return create_engine(
        "sqlite://",
        creator=lambda: connection,
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )


def extract_text(content) -> str:
    """Normalize string or Gemini content-block list into clean plain text."""
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            elif isinstance(item, str):
                parts.append(item)
            elif hasattr(item, "text"):
                parts.append(str(item.text))
        return "\n".join(p for p in parts if p).strip()
    return str(content)
