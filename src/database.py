"""Creates the SQLite database for the Question Paper Analyser."""
import sqlite3
from pathlib import Path

# The database file is kept in the data folder, which is not uploaded to GitHub
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "analyser.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL);

CREATE TABLE IF NOT EXISTS units (
    id INTEGER PRIMARY KEY,
    subject_id INTEGER NOT NULL REFERENCES subjects(id),
    name TEXT NOT NULL, position INTEGER);

CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY,
    unit_id INTEGER NOT NULL REFERENCES units(id),
    name TEXT NOT NULL, extra_keywords TEXT);

CREATE TABLE IF NOT EXISTS papers (
    id INTEGER PRIMARY KEY,
    subject_id INTEGER NOT NULL REFERENCES subjects(id),
    year INTEGER, exam_type TEXT, file_name TEXT);

CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY,
    paper_id INTEGER NOT NULL REFERENCES papers(id),
    number TEXT, text TEXT NOT NULL, marks REAL,
    section TEXT, normalised_text TEXT);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY,
    question_id INTEGER NOT NULL REFERENCES questions(id),
    task TEXT, label TEXT, score REAL, method TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS human_labels (
    id INTEGER PRIMARY KEY,
    question_id INTEGER NOT NULL REFERENCES questions(id),
    annotator TEXT, topic_id INTEGER REFERENCES topics(id),
    bloom_level TEXT, source TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);

CREATE TABLE IF NOT EXISTS similarity_pairs (
    id INTEGER PRIMARY KEY,
    question_a INTEGER NOT NULL REFERENCES questions(id),
    question_b INTEGER NOT NULL REFERENCES questions(id),
    score REAL, kind TEXT, decision TEXT, decided_at TEXT);

CREATE TABLE IF NOT EXISTS experiment_results (
    id INTEGER PRIMARY KEY,
    experiment TEXT, method TEXT, setting TEXT, metric TEXT, value REAL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""


def get_connection(db_path=DB_PATH):
    """Open the database and switch on foreign key checking."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables(db_path=DB_PATH):
    """Create the data folder and all tables if they do not exist."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = ? ORDER BY name", ("table",)
    ).fetchall()
    conn.close()
    return [row[0] for row in rows]


if __name__ == "__main__":
    tables = create_tables()
    print("Database ready. Tables:", len(tables))
    for name in tables:
        print(" -", name)