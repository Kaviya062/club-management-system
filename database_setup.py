import sqlite3
import os
from werkzeug.security import generate_password_hash

# Connect to the database
os.makedirs("database", exist_ok=True)

connection = sqlite3.connect("database/clubora.db")

# Create a cursor
cursor = connection.cursor()

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    roll_no TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    degree TEXT,
    branch TEXT,
    section TEXT
)
""")
# Create clubs table
cursor.execute("""
CREATE TABLE IF NOT EXISTS clubs (
    club_id INTEGER PRIMARY KEY AUTOINCREMENT,
    club_name TEXT NOT NULL,
    description TEXT,
    total_capacity INTEGER NOT NULL,
    current_members INTEGER DEFAULT 0
)
""")
# Create club heads table
cursor.execute("""
CREATE TABLE IF NOT EXISTS club_heads (
    head_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    club_id INTEGER UNIQUE NOT NULL,
    FOREIGN KEY (club_id) REFERENCES clubs(club_id)
)
""")
# Create join requests table
cursor.execute("""
CREATE TABLE IF NOT EXISTS join_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT NOT NULL,
    club_id INTEGER NOT NULL,
    status TEXT DEFAULT 'Pending',
    FOREIGN KEY (roll_no) REFERENCES students(roll_no),
    FOREIGN KEY (club_id) REFERENCES clubs(club_id),
    UNIQUE (roll_no, club_id)
)
""")
# Create events table
cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_name TEXT NOT NULL,
    event_date TEXT NOT NULL,
    description TEXT,
    club_id INTEGER,
    FOREIGN KEY (club_id) REFERENCES clubs(club_id)
)
""")
# Create event registrations table
cursor.execute("""
CREATE TABLE IF NOT EXISTS event_registrations (
    registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT NOT NULL,
    event_id INTEGER NOT NULL,
    FOREIGN KEY (roll_no) REFERENCES students(roll_no),
    FOREIGN KEY (event_id) REFERENCES events(event_id),
    UNIQUE (roll_no, event_id)
)
""")
# Insert sample clubs
clubs = [
    ("Coding Club", "A club for programming and coding enthusiasts.", 50, 45),
    ("Robotics Club", "A club for robotics and automation enthusiasts.", 30, 30),
    ("Photography Club", "A club for photography lovers.", 40, 25),
    ("Music Club", "A club for music and singing enthusiasts.", 50, 38),
    ("Dance Club", "A club for dance enthusiasts.", 35, 35),
    ("Literary Club", "A club for writing, reading and literature.", 35, 20)
]

for club in clubs:

    existing_club = cursor.execute(
        "SELECT club_id FROM clubs WHERE club_name = ?",
        (club[0],)
    ).fetchone()

    if not existing_club:
        cursor.execute("""
        INSERT INTO clubs
        (club_name, description, total_capacity, current_members)
        VALUES (?, ?, ?, ?)
        """, club)
# Insert sample club head accounts

club_heads = [
    ("Coding Head", "coding@college.edu", "coding123", "Coding Club"),
    ("Robotics Head", "robotics@college.edu", "robotics123", "Robotics Club"),
    ("Photography Head", "photography@college.edu", "photo123", "Photography Club"),
    ("Music Head", "music@college.edu", "music123", "Music Club"),
    ("Dance Head", "dance@college.edu", "dance123", "Dance Club"),
    ("Literary Head", "literary@college.edu", "literary123", "Literary Club")
]

for name, email, password, club_name in club_heads:

    club = cursor.execute(
        "SELECT club_id FROM clubs WHERE club_name = ?",
        (club_name,)
    ).fetchone()

    if club:
        cursor.execute("""
        INSERT OR IGNORE INTO club_heads
        (name, email, password_hash, club_id)
        VALUES (?, ?, ?, ?)
        """, (
            name,
            email,
            generate_password_hash(password),
            club[0]
        ))
# Insert sample student records
students = [
    ("727626BCS064", "Kavyaasree S", "B.E", "CSE", "B"),
    ("727626BCS062", "Kaviya S", "B.E", "CSE", "B"),
    ("727626BCS067", "Kousika K", "B.E", "CSE", "B"),
    ("727626BCS060", "Kathicksha", "B.E", "CSE", "A"),
    ("727626BCS100", "Nithish R V", "B.E", "CSE", "B"),
    ("727626BCS075", "Madhav M R", "B.E", "CSE", "B"),
    ("727626BCS107", "Divakar R B", "B.E", "CSE", "B"),
    ("727626BCS087", "Monika R", "B.E", "CSE", "B"),
    ("727626BCS120", "Sadhana R", "B.E", "CSE", "B"),
    ("727626BCS091", "Nandhini S", "B.E", "CSE", "B")
]

cursor.executemany("""
INSERT OR IGNORE INTO students
(roll_no, name, degree, branch, section)
VALUES (?, ?, ?, ?, ?)
""", students)
# Save changes
connection.commit()

# Close connection
connection.close()

print("Database and students table created successfully!")
