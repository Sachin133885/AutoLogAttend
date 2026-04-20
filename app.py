from flask import Flask, render_template, request, redirect, session
import csv
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"
app = Flask(__name__)
app.secret_key = "secret123"


def save_csv_dict(filename, data):
    import csv

    if not data:
        return

    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)




def ensure_files():
    if not os.path.exists("students.csv"):
        with open("students.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["student_id", "name", "username", "password"])

    if not os.path.exists("teachers.csv"):
        with open("teachers.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["teacher_id", "name", "username", "password"])

    if not os.path.exists("classes.csv"):
        with open("classes.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["class_id", "course", "date", "start", "end", "teacher_id", "id_start", "id_end"])

    if not os.path.exists("attendance.csv"):
        with open("attendance.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["class_id", "student_id", "username", "check_in", "check_out", "duration", "status"])

def load_csv_dict(filename):
    data = []
    if os.path.exists(filename):
        with open(filename, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(row)
    return data


def write_csv_dict(filename, fieldnames, rows):
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/admin", methods=["GET", "POST"])
@app.route("/admin_login", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == "admin" and password == "admin":
            session.clear()
            session["admin"] = True
            return redirect("/admin_dashboard")

    return render_template("admin_login.html")


@app.route("/admin_dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect("/admin")

    students = load_csv_dict("students.csv")
    teachers = load_csv_dict("teachers.csv")
    classes = load_csv_dict("classes.csv")
    attendance = load_csv_dict("attendance.csv")

    return render_template(
        "dashboard.html",
        students=students,
        teachers=teachers,
        classes=classes,
        attendance=attendance
    )


@app.route("/add_student", methods=["POST"])
def add_student():
    if not session.get("admin"):
        return redirect("/admin")

    student_id = request.form.get("student_id", "").strip()
    name = request.form.get("name", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    if not student_id or not name or not username or not password:
        return redirect("/admin_dashboard")

    students = load_csv_dict("students.csv")
    for s in students:
        if s["username"] == username or s["student_id"] == student_id:
            return redirect("/admin_dashboard")

    with open("students.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([student_id, name, username, password])

    return redirect("/admin_dashboard")


@app.route("/add_teacher", methods=["POST"])
def add_teacher():
    if not session.get("admin"):
        return redirect("/admin")

    teacher_id = request.form.get("teacher_id", "").strip()
    name = request.form.get("name", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    if not teacher_id or not name or not username or not password:
        return redirect("/admin_dashboard")

    teachers = load_csv_dict("teachers.csv")
    for t in teachers:
        if t["username"] == username or t["teacher_id"] == teacher_id:
            return redirect("/admin_dashboard")

    with open("teachers.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([teacher_id, name, username, password])

    return redirect("/admin_dashboard")


@app.route("/add_class", methods=["POST"])
def add_class():
    if not session.get("admin"):
        return redirect("/admin")

    class_id = request.form.get("class_id", "").strip()
    course = request.form.get("course", "").strip()
    date = request.form.get("date", "").strip()
    start = request.form.get("start", "").strip()
    end = request.form.get("end", "").strip()
    teacher_id = request.form.get("teacher_id", "").strip()
    id_start = request.form.get("id_start", "").strip()
    id_end = request.form.get("id_end", "").strip()

    if not class_id or not course or not date or not start or not end or not teacher_id or not id_start or not id_end:
        return redirect("/admin_dashboard")

    classes = load_csv_dict("classes.csv")
    for c in classes:
        if c["class_id"] == class_id:
            return redirect("/admin_dashboard")

    teachers = load_csv_dict("teachers.csv")
    valid_teacher = any(t["teacher_id"] == teacher_id for t in teachers)
    if not valid_teacher:
        return redirect("/admin_dashboard")

    with open("classes.csv", "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([class_id, course, date, start, end, teacher_id, id_start, id_end])

    return redirect("/admin_dashboard")


@app.route("/edit_student/<student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    if not session.get("admin"):
        return redirect("/admin")

    students = load_csv_dict("students.csv")

    if request.method == "POST":
        for s in students:
            if s["student_id"] == student_id:
                s["name"] = request.form.get("name", "").strip()
                s["username"] = request.form.get("username", "").strip()
                s["password"] = request.form.get("password", "").strip()
                break

        write_csv_dict(
            "students.csv",
            ["student_id", "name", "username", "password"],
            students
        )
        return redirect("/admin_dashboard")

    student = next((s for s in students if s["student_id"] == student_id), None)
    if not student:
        return redirect("/admin_dashboard")

    return render_template("edit_student.html", student=student)


@app.route("/edit_teacher/<teacher_id>", methods=["GET", "POST"])
def edit_teacher(teacher_id):
    if not session.get("admin"):
        return redirect("/admin")

    teachers = load_csv_dict("teachers.csv")

    if request.method == "POST":
        for t in teachers:
            if t["teacher_id"] == teacher_id:
                t["name"] = request.form.get("name", "").strip()
                t["username"] = request.form.get("username", "").strip()
                t["password"] = request.form.get("password", "").strip()
                break

        write_csv_dict(
            "teachers.csv",
            ["teacher_id", "name", "username", "password"],
            teachers
        )
        return redirect("/admin_dashboard")

    teacher = next((t for t in teachers if t["teacher_id"] == teacher_id), None)
    if not teacher:
        return redirect("/admin_dashboard")

    return render_template("edit_teacher.html", teacher=teacher)


@app.route("/edit_class/<class_id>", methods=["GET", "POST"])
def edit_class(class_id):
    if not session.get("admin"):
        return redirect("/admin")

    classes = load_csv_dict("classes.csv")

    if request.method == "POST":
        for c in classes:
            if c["class_id"] == class_id:
                c["course"] = request.form.get("course", "").strip()
                c["date"] = request.form.get("date", "").strip()
                c["start"] = request.form.get("start", "").strip()
                c["end"] = request.form.get("end", "").strip()
                c["teacher_id"] = request.form.get("teacher_id", "").strip()
                c["id_start"] = request.form.get("id_start", "").strip()
                c["id_end"] = request.form.get("id_end", "").strip()
                break

        write_csv_dict(
            "classes.csv",
            ["class_id", "course", "date", "start", "end", "teacher_id", "id_start", "id_end"],
            classes
        )
        return redirect("/admin_dashboard")

    cls = next((c for c in classes if c["class_id"] == class_id), None)
    if not cls:
        return redirect("/admin_dashboard")

    return render_template("edit_class.html", cls=cls)


@app.route("/teacher_login", methods=["GET", "POST"])
def teacher_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        teachers = load_csv_dict("teachers.csv")
        for t in teachers:
            if t["username"] == username and t["password"] == password:
                session.clear()
                session["teacher"] = True
                session["teacher_id"] = t["teacher_id"]
                session["teacher_name"] = t["name"]
                return redirect("/teacher_dashboard")

    return render_template("teacher_login.html")


@app.route("/teacher_dashboard")
def teacher_dashboard():
    if "teacher_id" not in session:
        return redirect("/teacher_login")

    teacher_id = session["teacher_id"]

    classes = load_csv_dict("classes.csv")
    attendance = load_csv_dict("attendance.csv")

    # ✅ SHOW ALL CLASSES FOR THIS TEACHER (PAST + TODAY)
    teacher_classes = [c for c in classes if c["teacher_id"] == str(teacher_id)]

    return render_template(
        "teacher_dashboard.html",
        classes=teacher_classes,
        attendance=attendance
    )

@app.route("/student_login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        students = load_csv_dict("students.csv")

        for s in students:
            if s["username"] == username and s["password"] == password:
                session["student"] = True
                session["student_id"] = s["student_id"]
                session["username"] = s["username"]   # ✅ IMPORTANT FIX
                return redirect("/student_dashboard")

        return "Invalid Login"

    return render_template("student_login.html")

@app.route("/student_dashboard")
def student_dashboard():
    if "student_id" not in session:
        return redirect("/student_login")

    student_id = session["student_id"]

    classes = load_csv_dict("classes.csv")
    attendance = load_csv_dict("attendance.csv")

    # today's classes (optional filter)
    today_classes = classes

    # ✅ FILTER ATTENDANCE FOR THIS STUDENT
    student_attendance = [
        a for a in attendance if a["student_id"] == str(student_id)
    ]

    return render_template(
        "student_dashboard.html",
        classes=today_classes,
        attendance=student_attendance
    )

@app.route("/check_in", methods=["POST"])
def check_in():
    if "student" not in session:
        return redirect("/student_login")

    username = session.get("username")
    student_id = session.get("student_id")

    if not username or not student_id:
        return redirect("/student_login")

    class_id = request.form["class_id"]

    attendance = load_csv_dict("attendance.csv")

    # 🔥 STRICT CHECK (NO DUPLICATES EVER)
    for a in attendance:
        if a["student_id"] == student_id and a["class_id"] == class_id:
            return redirect("/student_dashboard")  # already attended

    # ✅ NEW RECORD
    new_record = {
        "class_id": class_id,
        "student_id": student_id,
        "username": username,
        "check_in": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "check_out": "",
        "duration": "",
        "status": "Checked In"
    }

    attendance.append(new_record)
    save_csv_dict("attendance.csv", attendance)

    return redirect("/student_dashboard")

@app.route("/check_out", methods=["POST"])
def check_out():
    if not session.get("student"):
        return redirect("/student_login")

    student_id = session["student_id"]
    class_id = request.form["class_id"]

    attendance = load_csv_dict("attendance.csv")

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    updated = False

    # 🔥 UPDATE EXISTING RECORD (IMPORTANT FIX)
    for row in attendance:
        if (
            row["student_id"] == student_id
            and row["class_id"] == class_id
            and row["check_out"] == ""
        ):
            row["check_out"] = now
            row["status"] = "Present"
            updated = True
            break

    save_csv_dict("attendance.csv", attendance)

    return redirect("/student_dashboard") 


@app.route("/delete_student/<student_id>")
def delete_student(student_id):
    if not session.get("admin"):
        return redirect("/admin")

    students = load_csv_dict("students.csv")
    students = [s for s in students if s["student_id"] != student_id]

    write_csv_dict(
        "students.csv",
        ["student_id", "name", "username", "password"],
        students
    )

    return redirect("/admin_dashboard")


@app.route("/delete_teacher/<teacher_id>")
def delete_teacher(teacher_id):
    if not session.get("admin"):
        return redirect("/admin")

    teachers = load_csv_dict("teachers.csv")
    teachers = [t for t in teachers if t["teacher_id"] != teacher_id]

    write_csv_dict(
        "teachers.csv",
        ["teacher_id", "name", "username", "password"],
        teachers
    )

    classes = load_csv_dict("classes.csv")
    classes = [c for c in classes if c["teacher_id"] != teacher_id]

    write_csv_dict(
        "classes.csv",
        ["class_id", "course", "date", "start", "end", "teacher_id", "id_start", "id_end"],
        classes
    )

    return redirect("/admin_dashboard")


@app.route("/delete_class/<class_id>")
def delete_class(class_id):
    if not session.get("admin"):
        return redirect("/admin")

    classes = load_csv_dict("classes.csv")
    classes = [c for c in classes if c["class_id"] != class_id]

    write_csv_dict(
        "classes.csv",
        ["class_id", "course", "date", "start", "end", "teacher_id", "id_start", "id_end"],
        classes
    )

    attendance = load_csv_dict("attendance.csv")
    attendance = [a for a in attendance if a["class_id"] != class_id]

    write_csv_dict(
        "attendance.csv",
        ["class_id", "student_id", "username", "check_in", "check_out", "duration_minutes", "status"],
        attendance
    )

    return redirect("/admin_dashboard")

@app.route("/teacher_report/<class_id>")
def teacher_report(class_id):

    if "teacher_id" not in session:
        return redirect("/teacher_login")

    attendance = load_csv_dict("attendance.csv")

    # ✅ FILTER ONLY THIS CLASS
    records = [a for a in attendance if a["class_id"] == class_id]

    return render_template(
        "teacher_report.html",
        class_id=class_id,
        records=records
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
# ==============================
# STUDENT HISTORY
# ==============================
@app.route("/student_history")
def student_history():
    if not session.get("student"):
        return redirect("/student_login")

    student_id = session["student_id"]
    attendance = load_csv_dict("attendance.csv")

    history = [a for a in attendance if a["student_id"] == student_id]

    total_classes = len(history)
    present_classes = sum(1 for h in history if h["status"] == "Present")

    percentage = 0
    if total_classes > 0:
        percentage = round((present_classes / total_classes) * 100, 2)

    return render_template(
        "student_history.html",
        history=history,
        percentage=percentage
    )


# ==============================
# CLASS ANALYTICS (TEACHER)
# ==============================
@app.route("/class_analytics/<class_id>")
def class_analytics(class_id):
    if not session.get("teacher"):
        return redirect("/teacher_login")

    attendance = load_csv_dict("attendance.csv")

    class_records = [a for a in attendance if a["class_id"] == class_id]

    total = len(class_records)
    present = sum(1 for a in class_records if a["status"] == "Present")
    absent = total - present

    percentage = 0
    if total > 0:
        percentage = round((present / total) * 100, 2)

    return render_template(
        "class_analytics.html",
        class_id=class_id,
        total=total,
        present=present,
        absent=absent,
        percentage=percentage
    )

if __name__ == "__main__":
    ensure_files()
    import os

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
