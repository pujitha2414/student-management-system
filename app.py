from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            course TEXT NOT NULL,
            year TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    search = request.args.get("search", "")

    conn = get_db()

    students = conn.execute("""
        SELECT * FROM students
        WHERE name LIKE ? OR email LIKE ?
        ORDER BY id DESC
    """, (f"%{search}%", f"%{search}%")).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        students=students,
        total=total,
        search=search
    )

@app.route("/add", methods=["POST"])
def add_student():

    name = request.form["name"].strip()
    email = request.form["email"].strip()
    course = request.form["course"].strip()
    year = request.form["year"]

    if name and email and course and year:
        conn = get_db()

        conn.execute("""
            INSERT INTO students (name, email, course, year)
            VALUES (?, ?, ?, ?)
        """, (name, email, course, year))

        conn.commit()
        conn.close()

    return redirect("/")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = get_db()

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        course = request.form["course"].strip()
        year = request.form["year"]

        if name and email and course and year:
            conn.execute("""
                UPDATE students
                SET name=?, email=?, course=?, year=?
                WHERE id=?
            """, (name, email, course, year, id))

            conn.commit()

        conn.close()
        return redirect("/")

    student = conn.execute(
        "SELECT * FROM students WHERE id=?", (id,)
    ).fetchone()

    conn.close()

    if student is None:
        return "Student not found", 404

    return render_template("edit.html", student=student)

@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM students WHERE id=?", (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
