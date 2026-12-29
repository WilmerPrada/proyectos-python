"""SQLite database layer for LearnTrack Academy.

Three related tables:
- courses:     the catalogue of courses offered by the academy.
- students:    people enrolled at the academy.
- enrollments: many-to-many link between students and courses,
               with a status (confirmed / waitlisted / completed).
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("LEARNTRACK_DB", os.path.join(BASE_DIR, "learntrack.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS courses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    category    TEXT NOT NULL,
    level       TEXT NOT NULL DEFAULT 'Beginner',
    instructor  TEXT NOT NULL,
    seats       INTEGER NOT NULL DEFAULT 20 CHECK (seats > 0),
    price       REAL NOT NULL DEFAULT 0 CHECK (price >= 0),
    starts_on   TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS students (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email     TEXT NOT NULL UNIQUE,
    city      TEXT NOT NULL DEFAULT '',
    joined_on TEXT NOT NULL DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS enrollments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id   INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    status      TEXT NOT NULL DEFAULT 'Confirmed'
                CHECK (status IN ('Confirmed', 'Waitlisted', 'Completed')),
    enrolled_on TEXT NOT NULL DEFAULT (date('now')),
    UNIQUE (course_id, student_id)
);
"""

SEED_COURSES = [
    ("Python from Zero", "Programming", "Beginner", "Ada Moreno", 24, 149.0,
     "2027-01-12", "Variables, loops, functions and a first small project."),
    ("Flask Web APIs", "Programming", "Intermediate", "Bruno Keller", 18, 219.0,
     "2027-01-19", "Build and test JSON APIs with Flask and SQLite."),
    ("Data Analysis with Pandas", "Data", "Intermediate", "Clara Nguyen", 20, 199.0,
     "2027-02-02", "Clean, explore and chart real-world datasets."),
    ("UI Design Basics", "Design", "Beginner", "Dario Fontana", 16, 129.0,
     "2027-01-26", "Layout, colour and typography for friendly interfaces."),
    ("Cybersecurity Essentials", "Security", "Advanced", "Elena Petrova", 14, 289.0,
     "2027-02-09", "Threat models, passwords, networks and safe habits."),
    ("English for Developers", "Languages", "Beginner", "Fiona Walsh", 30, 99.0,
     "2027-01-15", "Technical vocabulary, meetings and code reviews in English."),
]

SEED_STUDENTS = [
    ("Alex Rivera", "alex.rivera@example.com", "Madrid"),
    ("Beatriz Lima", "beatriz.lima@example.com", "Lisbon"),
    ("Carlos Mendez", "carlos.mendez@example.com", "Valencia"),
    ("Diana Osei", "diana.osei@example.com", "Accra"),
    ("Emil Novak", "emil.novak@example.com", "Prague"),
    ("Farah Haddad", "farah.haddad@example.com", "Beirut"),
    ("Greta Lindqvist", "greta.lindqvist@example.com", "Stockholm"),
    ("Hugo Martin", "hugo.martin@example.com", "Lyon"),
]

# (course index, student index, status) using 1-based ids after seeding.
SEED_ENROLLMENTS = [
    (1, 1, "Confirmed"), (1, 2, "Confirmed"), (1, 3, "Waitlisted"),
    (2, 1, "Confirmed"), (2, 4, "Confirmed"),
    (3, 5, "Confirmed"), (3, 6, "Completed"),
    (4, 7, "Confirmed"), (5, 8, "Confirmed"), (6, 2, "Confirmed"),
    (6, 3, "Confirmed"), (4, 6, "Waitlisted"),
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables and load fictional sample data on first run."""
    conn = get_db()
    try:
        conn.executescript(SCHEMA)
        count = conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO courses (title, category, level, instructor, seats,"
                " price, starts_on, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                SEED_COURSES,
            )
            conn.executemany(
                "INSERT INTO students (full_name, email, city) VALUES (?, ?, ?)",
                SEED_STUDENTS,
            )
            conn.executemany(
                "INSERT INTO enrollments (course_id, student_id, status)"
                " VALUES (?, ?, ?)",
                SEED_ENROLLMENTS,
            )
        conn.commit()
    finally:
        conn.close()
