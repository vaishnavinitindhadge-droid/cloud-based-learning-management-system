import sqlite3

conn = sqlite3.connect("lms.db")
cursor = conn.cursor()

# Insert Courses
courses = [
    ("Python Programming", "Learn Python from basics to advanced."),
    ("Cloud Computing", "Learn AWS EC2, S3 and cloud technologies."),
    ("Big Data", "Learn Hadoop, HDFS and Apache Spark."),
    ("Database Management", "Learn SQL and database concepts.")
]

cursor.executemany(
    "INSERT INTO courses (course_name, description) VALUES (?, ?)",
    courses
)

# Insert Notes
notes = [
    ("Python Programming", "python_notes.pdf"),
    ("Cloud Computing", "cloud_notes.pdf"),
    ("Big Data", "bigdata_notes.pdf")
]

cursor.executemany(
    "INSERT INTO notes (title, file_name) VALUES (?, ?)",
    notes
)

# Insert Assignments
assignments = [
    ("Python Assignment", "Write a Python program using functions."),
    ("Cloud Computing Assignment", "Explain AWS EC2 and S3 services."),
    ("Big Data Assignment", "Explain Hadoop HDFS architecture.")
]

cursor.executemany(
    "INSERT INTO assignments (title, description) VALUES (?, ?)",
    assignments
)

# Insert Results
results = [
    ("student@example.com", "Cloud Computing", 85),
    ("student@example.com", "Python Programming", 80),
    ("student@example.com", "Big Data", 88)
]

cursor.executemany(
    "INSERT INTO results (student_email, subject, marks) VALUES (?, ?, ?)",
    results
)

conn.commit()
conn.close()

print("LMS Demo Data Inserted Successfully!")