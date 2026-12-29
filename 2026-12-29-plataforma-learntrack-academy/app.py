"""LearnTrack Academy — a short, professional course & student platform.

Flask + SQLite (standard-library sqlite3). English by default with an
ES/EN language toggle in the navigation of every page.

Run:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000
"""
import os
import re
from datetime import date

from flask import (Flask, abort, flash, redirect, render_template,
                   request, url_for)

from db import get_db, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

CATEGORIES = ["Programming", "Data", "Design", "Security", "Languages", "Business"]
LEVELS = ["Beginner", "Intermediate", "Advanced"]
STATUSES = ["Confirmed", "Waitlisted", "Completed"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def flash_bilingual(en, es, category="success"):
    """Flash a message carrying both languages for the ES/EN toggle."""
    flash({"en": en, "es": es}, category)


@app.context_processor
def inject_globals():
    return {"current_year": date.today().year}


# ---------------------------------------------------------------- dashboard
@app.route("/")
def dashboard():
    conn = get_db()
    stats = {
        "courses": conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0],
        "students": conn.execute("SELECT COUNT(*) FROM students").fetchone()[0],
        "enrollments": conn.execute(
            "SELECT COUNT(*) FROM enrollments WHERE status = 'Confirmed'"
        ).fetchone()[0],
        "revenue": conn.execute(
            "SELECT COALESCE(SUM(c.price), 0) FROM enrollments e"
            " JOIN courses c ON c.id = e.course_id"
            " WHERE e.status IN ('Confirmed', 'Completed')"
        ).fetchone()[0],
    }
    popular = conn.execute(
        "SELECT c.*, COUNT(e.id) AS enrolled FROM courses c"
        " LEFT JOIN enrollments e ON e.course_id = c.id AND e.status = 'Confirmed'"
        " GROUP BY c.id ORDER BY enrolled DESC, c.starts_on LIMIT 4"
    ).fetchall()
    recent = conn.execute(
        "SELECT e.*, s.full_name, c.title AS course_title FROM enrollments e"
        " JOIN students s ON s.id = e.student_id"
        " JOIN courses c ON c.id = e.course_id"
        " ORDER BY e.id DESC LIMIT 6"
    ).fetchall()
    conn.close()
    return render_template("dashboard.html", stats=stats,
                           popular=popular, recent=recent)


# ------------------------------------------------------------------ courses
@app.route("/courses")
def courses():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    level = request.args.get("level", "")
    sql = (
        "SELECT c.*, COUNT(e.id) AS enrolled FROM courses c"
        " LEFT JOIN enrollments e ON e.course_id = c.id AND e.status = 'Confirmed'"
        " WHERE 1 = 1"
    )
    params = []
    if q:
        sql += " AND (c.title LIKE ? OR c.instructor LIKE ?)"
        params += [f"%{q}%", f"%{q}%"]
    if category in CATEGORIES:
        sql += " AND c.category = ?"
        params.append(category)
    if level in LEVELS:
        sql += " AND c.level = ?"
        params.append(level)
    sql += " GROUP BY c.id ORDER BY c.starts_on, c.title"
    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return render_template("courses.html", courses=rows, q=q,
                           category=category, level=level,
                           categories=CATEGORIES, levels=LEVELS)


def _course_from_form(form):
    errors = []
    title = form.get("title", "").strip()
    category = form.get("category", "")
    level = form.get("level", "")
    instructor = form.get("instructor", "").strip()
    starts_on = form.get("starts_on", "").strip()
    description = form.get("description", "").strip()
    try:
        seats = int(form.get("seats", ""))
        if seats <= 0:
            raise ValueError
    except ValueError:
        seats, errors = 0, errors + ["seats"]
    try:
        price = float(form.get("price", ""))
        if price < 0:
            raise ValueError
    except ValueError:
        price, errors = 0.0, errors + ["price"]
    if len(title) < 3:
        errors.append("title")
    if category not in CATEGORIES:
        errors.append("category")
    if level not in LEVELS:
        errors.append("level")
    if len(instructor) < 3:
        errors.append("instructor")
    try:
        date.fromisoformat(starts_on)
    except ValueError:
        errors.append("starts_on")
    data = dict(title=title, category=category, level=level,
                instructor=instructor, seats=seats, price=price,
                starts_on=starts_on, description=description)
    return data, errors


@app.route("/courses/new", methods=["GET", "POST"])
def course_new():
    if request.method == "POST":
        data, errors = _course_from_form(request.form)
        if errors:
            flash_bilingual("Please review the highlighted fields.",
                            "Revisa los campos marcados.", "danger")
            return render_template("course_form.html", course=data,
                                   categories=CATEGORIES, levels=LEVELS,
                                   errors=errors, mode="new"), 400
        conn = get_db()
        cur = conn.execute(
            "INSERT INTO courses (title, category, level, instructor, seats,"
            " price, starts_on, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (data["title"], data["category"], data["level"], data["instructor"],
             data["seats"], data["price"], data["starts_on"], data["description"]),
        )
        conn.commit()
        new_id = cur.lastrowid
        conn.close()
        flash_bilingual("Course created.", "Curso creado.")
        return redirect(url_for("course_detail", course_id=new_id))
    return render_template("course_form.html", course={},
                           categories=CATEGORIES, levels=LEVELS,
                           errors=[], mode="new")


@app.route("/courses/<int:course_id>")
def course_detail(course_id):
    conn = get_db()
    course = conn.execute("SELECT * FROM courses WHERE id = ?",
                          (course_id,)).fetchone()
    if course is None:
        conn.close()
        abort(404)
    roster = conn.execute(
        "SELECT e.*, s.full_name, s.email, s.city FROM enrollments e"
        " JOIN students s ON s.id = e.student_id"
        " WHERE e.course_id = ? ORDER BY e.status, s.full_name",
        (course_id,),
    ).fetchall()
    conn.close()
    confirmed = sum(1 for r in roster if r["status"] == "Confirmed")
    return render_template("course_detail.html", course=course,
                           roster=roster, confirmed=confirmed)


@app.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
def course_edit(course_id):
    conn = get_db()
    course = conn.execute("SELECT * FROM courses WHERE id = ?",
                          (course_id,)).fetchone()
    if course is None:
        conn.close()
        abort(404)
    if request.method == "POST":
        data, errors = _course_from_form(request.form)
        if errors:
            conn.close()
            flash_bilingual("Please review the highlighted fields.",
                            "Revisa los campos marcados.", "danger")
            return render_template("course_form.html", course=data,
                                   categories=CATEGORIES, levels=LEVELS,
                                   errors=errors, mode="edit"), 400
        conn.execute(
            "UPDATE courses SET title = ?, category = ?, level = ?,"
            " instructor = ?, seats = ?, price = ?, starts_on = ?,"
            " description = ? WHERE id = ?",
            (data["title"], data["category"], data["level"], data["instructor"],
             data["seats"], data["price"], data["starts_on"],
             data["description"], course_id),
        )
        conn.commit()
        conn.close()
        flash_bilingual("Course updated.", "Curso actualizado.")
        return redirect(url_for("course_detail", course_id=course_id))
    conn.close()
    return render_template("course_form.html", course=dict(course),
                           categories=CATEGORIES, levels=LEVELS,
                           errors=[], mode="edit")


@app.route("/courses/<int:course_id>/delete", methods=["POST"])
def course_delete(course_id):
    conn = get_db()
    conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()
    conn.close()
    flash_bilingual("Course deleted.", "Curso eliminado.")
    return redirect(url_for("courses"))


# ----------------------------------------------------------------- students
@app.route("/students")
def students():
    q = request.args.get("q", "").strip()
    sql = (
        "SELECT s.*, COUNT(e.id) AS enrolled FROM students s"
        " LEFT JOIN enrollments e ON e.student_id = s.id"
        " WHERE 1 = 1"
    )
    params = []
    if q:
        sql += " AND (s.full_name LIKE ? OR s.email LIKE ? OR s.city LIKE ?)"
        params += [f"%{q}%"] * 3
    sql += " GROUP BY s.id ORDER BY s.full_name"
    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return render_template("students.html", students=rows, q=q)


def _student_from_form(form):
    errors = []
    full_name = form.get("full_name", "").strip()
    email = form.get("email", "").strip().lower()
    city = form.get("city", "").strip()
    if len(full_name) < 3:
        errors.append("full_name")
    if not EMAIL_RE.match(email):
        errors.append("email")
    return dict(full_name=full_name, email=email, city=city), errors


@app.route("/students/new", methods=["GET", "POST"])
def student_new():
    if request.method == "POST":
        data, errors = _student_from_form(request.form)
        conn = get_db()
        if not errors and conn.execute(
                "SELECT 1 FROM students WHERE email = ?",
                (data["email"],)).fetchone():
            errors.append("email_taken")
        if errors:
            conn.close()
            flash_bilingual("Please review the highlighted fields.",
                            "Revisa los campos marcados.", "danger")
            return render_template("student_form.html", student=data,
                                   errors=errors, mode="new"), 400
        conn.execute(
            "INSERT INTO students (full_name, email, city) VALUES (?, ?, ?)",
            (data["full_name"], data["email"], data["city"]),
        )
        conn.commit()
        conn.close()
        flash_bilingual("Student added.", "Alumno añadido.")
        return redirect(url_for("students"))
    return render_template("student_form.html", student={},
                           errors=[], mode="new")


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def student_edit(student_id):
    conn = get_db()
    student = conn.execute("SELECT * FROM students WHERE id = ?",
                           (student_id,)).fetchone()
    if student is None:
        conn.close()
        abort(404)
    if request.method == "POST":
        data, errors = _student_from_form(request.form)
        if not errors and conn.execute(
                "SELECT 1 FROM students WHERE email = ? AND id != ?",
                (data["email"], student_id)).fetchone():
            errors.append("email_taken")
        if errors:
            conn.close()
            flash_bilingual("Please review the highlighted fields.",
                            "Revisa los campos marcados.", "danger")
            return render_template("student_form.html", student=data,
                                   errors=errors, mode="edit"), 400
        conn.execute(
            "UPDATE students SET full_name = ?, email = ?, city = ? WHERE id = ?",
            (data["full_name"], data["email"], data["city"], student_id),
        )
        conn.commit()
        conn.close()
        flash_bilingual("Student updated.", "Alumno actualizado.")
        return redirect(url_for("students"))
    conn.close()
    return render_template("student_form.html", student=dict(student),
                           errors=[], mode="edit")


@app.route("/students/<int:student_id>/delete", methods=["POST"])
def student_delete(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    flash_bilingual("Student deleted.", "Alumno eliminado.")
    return redirect(url_for("students"))


# -------------------------------------------------------------- enrollments
@app.route("/enrollments", methods=["GET", "POST"])
def enrollments():
    conn = get_db()
    if request.method == "POST":
        try:
            course_id = int(request.form.get("course_id", ""))
            student_id = int(request.form.get("student_id", ""))
        except ValueError:
            course_id = student_id = 0
        status = request.form.get("status", "Confirmed")
        course = conn.execute("SELECT * FROM courses WHERE id = ?",
                              (course_id,)).fetchone()
        student = conn.execute("SELECT * FROM students WHERE id = ?",
                               (student_id,)).fetchone()
        if course is None or student is None or status not in STATUSES:
            flash_bilingual("Choose a valid course, student and status.",
                            "Elige un curso, alumno y estado válidos.", "danger")
        elif conn.execute(
                "SELECT 1 FROM enrollments WHERE course_id = ? AND student_id = ?",
                (course_id, student_id)).fetchone():
            flash_bilingual("That student is already enrolled in this course.",
                            "Ese alumno ya está matriculado en este curso.",
                            "warning")
        else:
            if status == "Confirmed":
                taken = conn.execute(
                    "SELECT COUNT(*) FROM enrollments"
                    " WHERE course_id = ? AND status = 'Confirmed'",
                    (course_id,)).fetchone()[0]
                if taken >= course["seats"]:
                    status = "Waitlisted"
                    flash_bilingual(
                        "The course is full, so the student joined the waitlist.",
                        "El curso está completo; el alumno pasó a lista de espera.",
                        "warning")
            conn.execute(
                "INSERT INTO enrollments (course_id, student_id, status)"
                " VALUES (?, ?, ?)", (course_id, student_id, status))
            conn.commit()
            flash_bilingual("Enrollment saved.", "Matrícula guardada.")
        conn.close()
        return redirect(url_for("enrollments"))

    status_filter = request.args.get("status", "")
    sql = (
        "SELECT e.*, s.full_name, c.title AS course_title FROM enrollments e"
        " JOIN students s ON s.id = e.student_id"
        " JOIN courses c ON c.id = e.course_id WHERE 1 = 1"
    )
    params = []
    if status_filter in STATUSES:
        sql += " AND e.status = ?"
        params.append(status_filter)
    sql += " ORDER BY e.id DESC"
    rows = conn.execute(sql, params).fetchall()
    all_courses = conn.execute(
        "SELECT id, title FROM courses ORDER BY title").fetchall()
    all_students = conn.execute(
        "SELECT id, full_name FROM students ORDER BY full_name").fetchall()
    conn.close()
    return render_template("enrollments.html", enrollments=rows,
                           courses=all_courses, students=all_students,
                           statuses=STATUSES, status_filter=status_filter)


@app.route("/enrollments/<int:enrollment_id>/status", methods=["POST"])
def enrollment_status(enrollment_id):
    status = request.form.get("status", "")
    if status in STATUSES:
        conn = get_db()
        conn.execute("UPDATE enrollments SET status = ? WHERE id = ?",
                     (status, enrollment_id))
        conn.commit()
        conn.close()
        flash_bilingual("Enrollment status updated.",
                        "Estado de la matrícula actualizado.")
    return redirect(request.referrer or url_for("enrollments"))


@app.route("/enrollments/<int:enrollment_id>/delete", methods=["POST"])
def enrollment_delete(enrollment_id):
    conn = get_db()
    conn.execute("DELETE FROM enrollments WHERE id = ?", (enrollment_id,))
    conn.commit()
    conn.close()
    flash_bilingual("Enrollment removed.", "Matrícula eliminada.")
    return redirect(request.referrer or url_for("enrollments"))


# --------------------------------------------------------------------- misc
@app.route("/help")
def help_page():
    return render_template("help.html")


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


init_db()

if __name__ == "__main__":
    app.run(debug=True)
