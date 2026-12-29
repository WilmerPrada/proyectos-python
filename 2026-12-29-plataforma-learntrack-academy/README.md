[🌐 Traducir al español](https://translate.google.com/translate?sl=en&tl=es&u=https://github.com/WilmerPrada/proyectos-python/blob/main/2026-12-29-plataforma-learntrack-academy/README.md)

# 🎓 LearnTrack Academy — Courses & Students Platform

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-database-003B57?logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)

**Keywords:** python · flask · sqlite · courses · students · enrollments · crud · bootstrap · backend · full-stack

A short, professional **course and student management platform** built with **Python (Flask)** and a real **SQLite** database. Manage a course catalogue, a student registry and their enrollments — with seat capacity, automatic waitlisting, search and filters — from a clean, responsive interface in English with an **ES/EN translator button** on every page. All sample data is fictional and original.

## ✨ Features

- **Dashboard** with live figures from the database: courses, students, confirmed enrollments and enrollment value, plus most popular courses (seat-occupancy bars) and latest enrollments.
- **Courses**: search by title or instructor, filter by category and level, and create, view, edit and delete records with server-side validation.
- **Course detail** with the full roster of enrolled students and seat occupancy.
- **Students**: search by name, email or city; create, edit and delete with unique-email validation.
- **Enrollments**: enroll any student in any course, filter by status (Confirmed / Waitlisted / Completed), change status inline, and remove enrollments. Duplicate enrollments are rejected, and a full course automatically sends new confirmed enrollments to the waitlist.
- **Help page**, custom **404**, bilingual confirmation messages, accessible responsive **Bootstrap 5** design with its own indigo/violet/amber identity, and an **ES/EN** button that translates the whole interface with vanilla JavaScript (English by default, choice remembered).

## 🗄️ Database schema

SQLite, created automatically on first run (`learntrack.db`, git-ignored) and seeded with fictional sample data:

```text
courses      (id, title, category, level, instructor, seats, price,
              starts_on, description, created_at)
students     (id, full_name, email UNIQUE, city, joined_on)
enrollments  (id, course_id → courses.id, student_id → students.id,
              status [Confirmed|Waitlisted|Completed], enrolled_on,
              UNIQUE (course_id, student_id))
```

`enrollments` is the many-to-many link between `courses` and `students`, with foreign keys and `ON DELETE CASCADE`.

## 📁 Structure

```text
app.py            Flask routes, validation and business rules
db.py             SQLite schema, connection helper and fictional seed data
requirements.txt  Flask
templates/        base, dashboard, courses, course form/detail,
                  students, student form, enrollments, help, 404
static/css/       Custom identity on top of Bootstrap 5 (CDN)
static/js/        ES/EN translator (vanilla JavaScript)
```

## ▶️ How to run

```bash
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000>. The database is created and seeded on first start; delete `learntrack.db` to reset the demo data.

## 🛠️ Technologies

Python · Flask · SQLite (`sqlite3` standard library) · Bootstrap 5 · HTML · CSS · JavaScript

---

© 2026 Wilmer Prada. All rights reserved.
