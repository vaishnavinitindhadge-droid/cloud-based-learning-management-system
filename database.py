import sqlite3
from werkzeug.security import generate_password_hash


conn = sqlite3.connect("lms.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

email = "student@example.com"
password = generate_password_hash("Student@123")

cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
user = cursor.fetchone()

if user:
    cursor.execute("""
        UPDATE users
        SET password = ?, role = 'student'
        WHERE email = ?
    """, (password, email))
else:
    cursor.execute("""
        INSERT INTO users (name, email, password, role)
        VALUES (?, ?, ?, ?)
    """, ("Demo Student", email, password, "student"))

conn.commit()
conn.close()

print("Student account updated successfully!")
print("Email: student@example.com")
print("Password: Student@123")