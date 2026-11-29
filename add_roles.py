import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.connect("lms.db")
cursor = conn.cursor()

users = [
    ("Demo Teacher", "teacher@example.com",
     generate_password_hash("Teacher@123"), "teacher"),

    ("Demo Admin", "admin@example.com",
     generate_password_hash("Admin@123"), "admin")
]

for user in users:
    cursor.execute("""
        INSERT OR IGNORE INTO users (name, email, password, role)
        VALUES (?, ?, ?, ?)
    """, user)

conn.commit()
conn.close()

print("Teacher and Admin accounts created successfully!")
print("Teacher Email: teacher@example.com")
print("Teacher Password: Teacher@123")
print("Admin Email: admin@example.com")
print("Admin Password: Admin@123")