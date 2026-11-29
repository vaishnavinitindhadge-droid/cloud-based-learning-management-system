import sqlite3
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import check_password_hash

app = Flask(__name__)

# Secret key for session
app.secret_key = "cloud_lms_demo_secret_key_change_later"


# Database connection
def get_db_connection():
    conn = sqlite3.connect("lms.db")
    conn.row_factory = sqlite3.Row
    return conn


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Login Options Page
@app.route("/login")
def login():
    return render_template("login.html")


# Student Login
@app.route("/student-login", methods=["GET", "POST"])
def student_login():
    error = None

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE email = ? AND role = ?",
            (email, "student")
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["role"] = user["role"]

            return redirect("/student-dashboard")

        error = "Invalid email or password. Please try again."

    return render_template("student_login.html", error=error)

# Admin Login
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    error = None

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ? AND role = ?",
            (email, "admin")
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["role"] = user["role"]
            return redirect("/admin-dashboard")

        error = "Invalid admin email or password."

    return render_template("admin_login.html", error=error)


# Admin Dashboard
@app.route("/admin-dashboard")
def admin_dashboard():
    if session.get("role") != "admin":
        return redirect("/admin-login")

    conn = get_db_connection()

    counts = {
        "students": conn.execute(
            "SELECT COUNT(*) FROM users WHERE role='student'"
        ).fetchone()[0],

        "teachers": conn.execute(
            "SELECT COUNT(*) FROM users WHERE role='teacher'"
        ).fetchone()[0],

        "courses": conn.execute(
            "SELECT COUNT(*) FROM courses"
        ).fetchone()[0],

        "notes": conn.execute(
            "SELECT COUNT(*) FROM notes"
        ).fetchone()[0],

        "assignments": conn.execute(
            "SELECT COUNT(*) FROM assignments"
        ).fetchone()[0]
    }

    conn.close()

    return render_template(
        "admin_dashboard.html",
        name=session["user_name"],
        counts=counts
    )

# Teacher Login
@app.route("/teacher-login", methods=["GET", "POST"])
def teacher_login():
    error = None

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE email = ? AND role = ?",
            (email, "teacher")
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["role"] = user["role"]

            return redirect("/teacher-dashboard")

        error = "Invalid teacher email or password."

    return render_template("teacher_login.html", error=error)


# Teacher Dashboard
@app.route("/teacher-dashboard")
def teacher_dashboard():
    if session.get("role") != "teacher":
        return redirect("/teacher-login")

    return render_template(
        "teacher_dashboard.html",
        name=session["user_name"]
    )

# Admin Manage Users
@app.route("/admin/users")
def admin_users():
    if session.get("role") != "admin":
        return redirect("/admin-login")

    conn = get_db_connection()

    students = conn.execute(
        "SELECT id, name, email FROM users WHERE role = 'student'"
    ).fetchall()

    teachers = conn.execute(
        "SELECT id, name, email FROM users WHERE role = 'teacher'"
    ).fetchall()

    conn.close()

    return render_template(
        "admin_users.html",
        students=students,
        teachers=teachers
    )
# Admin Manage Courses
@app.route("/admin/courses")
def admin_courses():
    if session.get("role") != "admin":
        return redirect("/admin-login")

    conn = get_db_connection()
    courses = conn.execute(
        "SELECT * FROM courses"
    ).fetchall()
    conn.close()

    return render_template(
        "admin_courses.html",
        courses=courses
    )

# Admin Manage Notes
@app.route("/admin/notes")
def admin_notes():
    if session.get("role") != "admin":
        return redirect("/admin-login")

    conn = get_db_connection()
    notes = conn.execute(
        "SELECT * FROM notes"
    ).fetchall()
    conn.close()

    return render_template(
        "admin_notes.html",
        notes=notes
    )

# Admin Manage Assignments
@app.route("/admin/assignments")
def admin_assignments():
    if session.get("role") != "admin":
        return redirect("/admin-login")

    conn = get_db_connection()
    assignments = conn.execute("SELECT * FROM assignments").fetchall()
    conn.close()

    return render_template("admin_assignments.html", assignments=assignments)

# Teacher Manage Courses
@app.route("/teacher/courses", methods=["GET", "POST"])
def teacher_courses():
    if session.get("role") != "teacher":
        return redirect("/teacher-login")

    conn = get_db_connection()

    if request.method == "POST":
        course_name = request.form.get("course_name", "").strip()
        description = request.form.get("description", "").strip()

        if course_name:
            conn.execute(
                "INSERT INTO courses (course_name, description) VALUES (?, ?)",
                (course_name, description)
            )
            conn.commit()

    courses = conn.execute("SELECT * FROM courses").fetchall()
    conn.close()

    return render_template("teacher_courses.html", courses=courses)

# Teacher Manage Notes
@app.route("/teacher/notes", methods=["GET", "POST"])
def teacher_notes():
    if session.get("role") != "teacher":
        return redirect("/teacher-login")

    import os
    from werkzeug.utils import secure_filename

    upload_folder = os.path.join("static", "notes")
    os.makedirs(upload_folder, exist_ok=True)

    message = None

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        file = request.files.get("pdf_file")

        if not title or not file or not file.filename:
            message = "Please enter title and select a PDF."
        elif not file.filename.lower().endswith(".pdf"):
            message = "Only PDF files are allowed."
        else:
            filename = secure_filename(file.filename)

            if not filename:
                message = "Invalid file name."
            else:
                file.save(os.path.join(upload_folder, filename))

                conn = get_db_connection()
                conn.execute(
                    "INSERT INTO notes (title, file_name) VALUES (?, ?)",
                    (title, filename)
                )
                conn.commit()
                conn.close()

                message = "PDF uploaded successfully!"

    conn = get_db_connection()
    notes = conn.execute("SELECT * FROM notes").fetchall()
    conn.close()

    return render_template(
        "teacher_notes.html",
        notes=notes,
        message=message
    )

# Teacher Manage Assignments
@app.route("/teacher/assignments", methods=["GET", "POST"])
def teacher_assignments():
    if session.get("role") != "teacher":
        return redirect("/teacher-login")

    conn = get_db_connection()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()

        if title:
            conn.execute(
                "INSERT INTO assignments (title, description) VALUES (?, ?)",
                (title, description)
            )
            conn.commit()

    assignments = conn.execute(
        "SELECT * FROM assignments"
    ).fetchall()

    conn.close()

    return render_template(
        "teacher_assignments.html",
        assignments=assignments
    )

# Teacher View Student Results
@app.route("/teacher/results")
def teacher_results():
    if session.get("role") != "teacher":
        return redirect("/teacher-login")

    conn = get_db_connection()
    results = conn.execute(
        "SELECT * FROM results"
    ).fetchall()
    conn.close()

    return render_template(
        "teacher_results.html",
        results=results
    )
    
# Student Dashboard
@app.route("/student-dashboard")
def student_dashboard():
    if session.get("role") != "student":
        return redirect("/student-login")

    return render_template(
        "student_dashboard.html",
        name=session["user_name"]
    )


# Courses Page
@app.route("/courses")
def courses():
    if session.get("role") != "student":
        return redirect("/student-login")

    conn = get_db_connection()
    courses = conn.execute("SELECT * FROM courses").fetchall()
    conn.close()

    return render_template("courses.html", courses=courses)

# Study Notes Page
@app.route("/notes")
def notes():
    if session.get("role") != "student":
        return redirect("/student-login")

    conn = get_db_connection()
    notes = conn.execute("SELECT * FROM notes").fetchall()
    conn.close()

    return render_template("notes.html", notes=notes)


# Assignments Page
@app.route("/assignments")
def assignments():
    if session.get("role") != "student":
        return redirect("/student-login")

    conn = get_db_connection()
    assignments = conn.execute("SELECT * FROM assignments").fetchall()
    conn.close()

    return render_template("assignments.html", assignments=assignments)


# Results Page
@app.route("/results")
def results():
    if session.get("role") != "student":
        return redirect("/student-login")

    conn = get_db_connection()
    results = conn.execute(
        "SELECT * FROM results WHERE student_email = ?",
        (session.get("user_email"),)
    ).fetchall()
    conn.close()

    return render_template("results.html", results=results)


# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# Run Application
if __name__ == "__main__":
    app.run(debug=True)
