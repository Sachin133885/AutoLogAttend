import subprocess
import csv
from datetime import datetime


# -------------------------------
# Load students
# -------------------------------
def load_students():
    students = []
    with open("students.csv", "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            students.append(row)
    return students


# -------------------------------
# Load class schedule
# -------------------------------
def load_class_schedule():
    with open("class_schedule.csv", "r") as file:
        reader = csv.DictReader(file)
        return list(reader)[0]


# -------------------------------
# Get login logs
# -------------------------------
def get_login_logs():
    result = subprocess.run(["last"], capture_output=True, text=True)
    return result.stdout


# -------------------------------
# Parse logs (FIXED)
# -------------------------------
def parse_last_output(logs):
    sessions = []
    current_year = datetime.now().year

    lines = logs.split("\n")

    for line in lines:

        if not line.strip():
            continue

        if "wtmp begins" in line:
            continue

        parts = line.split()

        if len(parts) < 7:
            continue

        username = parts[0]

        # skip unwanted lines
        if username in ["reboot", "shutdown"]:
            continue

        if "login screen" in line:
            continue

        try:
            month = parts[4]
            day = parts[5]
            login_time_str = parts[6]

            login_dt = datetime.strptime(
                f"{current_year} {month} {day} {login_time_str}",
                "%Y %b %d %H:%M"
            )

            # HANDLE LOGOUT

            if "still logged in" in line:
                logout_dt = datetime.now()

            elif "-" in parts:
                dash_index = parts.index("-")

                if dash_index + 1 < len(parts):
                    logout_str = parts[dash_index + 1]

                    if logout_str in ["down", "crash"]:
                        continue

                    logout_dt = datetime.strptime(
                        f"{current_year} {month} {day} {logout_str}",
                        "%Y %b %d %H:%M"
                    )
                else:
                    continue
            else:
                continue

            if logout_dt <= login_dt:
                continue

            sessions.append({
                "username": username,
                "login": login_dt,
                "logout": logout_dt
            })

        except:
            continue

    return sessions


# -------------------------------
# Calculate overlap
# -------------------------------
def calculate_overlap_minutes(start1, end1, start2, end2):
    overlap_start = max(start1, start2)
    overlap_end = min(end1, end2)

    if overlap_start >= overlap_end:
        return 0

    return int((overlap_end - overlap_start).total_seconds() / 60)


# -------------------------------
# Mark attendance
# -------------------------------
def mark_attendance(students, sessions, class_start, class_end, min_minutes=10):
    records = []

    for student in students:
        username = student["username"]

        best_overlap = 0
        login_time = ""
        logout_time = ""
        duration = 0
        status = "Absent"

        for session in sessions:

            if session["username"] != username:
                continue

            overlap = calculate_overlap_minutes(
                session["login"],
                session["logout"],
                class_start,
                class_end
            )

            total_session = int(
                (session["logout"] - session["login"]).total_seconds() / 60
            )

            if overlap > best_overlap:
                best_overlap = overlap
                login_time = session["login"].strftime("%Y-%m-%d %H:%M")
                logout_time = session["logout"].strftime("%Y-%m-%d %H:%M")
                duration = total_session

        if best_overlap >= min_minutes:
            status = "Present"

        records.append({
            "student_id": student["student_id"],
            "name": student["name"],
            "username": username,
            "login_time": login_time,
            "logout_time": logout_time,
            "session_duration_min": duration,
            "overlap_min": best_overlap,
            "status": status
        })

    return records


# -------------------------------
# Save report
# -------------------------------
def save_report(records):
    with open("reports/attendance_report.csv", "w", newline="") as file:

        fieldnames = [
            "student_id",
            "name",
            "username",
            "login_time",
            "logout_time",
            "session_duration_min",
            "overlap_min",
            "status"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(records)


# -------------------------------
# MAIN
# -------------------------------
def main():

    print("\nAutoLogAttend System Running...\n")

    students = load_students()
    class_info = load_class_schedule()
    logs = get_login_logs()

    sessions = parse_last_output(logs)

    # DEBUG (optional)
    print("\nParsed Sessions:")
    for s in sessions:
        print(s)

    class_start = datetime.strptime(
        class_info["date"] + " " + class_info["start_time"],
        "%Y-%m-%d %H:%M"
    )

    class_end = datetime.strptime(
        class_info["date"] + " " + class_info["end_time"],
        "%Y-%m-%d %H:%M"
    )

    attendance = mark_attendance(
        students,
        sessions,
        class_start,
        class_end,
        min_minutes=10
    )

    print("\nAttendance Result:")
    for r in attendance:
        print(r)

    save_report(attendance)

    print("\nReport saved in reports/attendance_report.csv\n")


# -------------------------------
# RUN
# -------------------------------
if __name__ == "__main__":
    main()
