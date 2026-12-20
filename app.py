
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart Student Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_NAME = "student_management.db"

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background: #0B1120;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background: #111C30;
    border-right: 1px solid #24344F;
}

[data-testid="stSidebar"] h1 {
    color: #38BDF8;
}

.main-title {
    color: #F8FAFC;
    font-size: 34px;
    font-weight: 800;
}

.subtitle {
    color: #94A3B8;
    font-size: 15px;
}

.stat-card {
    background: linear-gradient(135deg, #172943, #102038);
    border: 1px solid #294565;
    border-radius: 14px;
    padding: 22px;
    min-height: 125px;
}

.stat-title {
    color: #94A3B8;
    font-size: 14px;
}

.stat-value {
    color: #38BDF8;
    font-size: 30px;
    font-weight: bold;
    margin-top: 10px;
}

.panel {
    background: #111C30;
    border: 1px solid #263B59;
    border-radius: 14px;
    padding: 22px;
}

.stButton button {
    background: #0284C7;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton button:hover {
    background: #0369A1;
    color: white;
}

h1, h2, h3 {
    color: #F8FAFC;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def execute(query, values=()):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(query, values)
    conn.commit()
    conn.close()


def fetch(query, values=()):
    conn = connect_db()
    df = pd.read_sql_query(query, conn, params=values)
    conn.close()
    return df


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        father_name TEXT,
        department TEXT,
        semester TEXT,
        email TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subjects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject_code TEXT UNIQUE,
        subject_name TEXT NOT NULL,
        teacher_name TEXT,
        semester TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        subject_id INTEGER,
        date TEXT NOT NULL,
        status TEXT,
        FOREIGN KEY(student_id) REFERENCES students(id),
        FOREIGN KEY(subject_id) REFERENCES subjects(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        subject_id INTEGER,
        exam_name TEXT,
        total_marks REAL,
        obtained_marks REAL,
        percentage REAL,
        grade TEXT,
        FOREIGN KEY(student_id) REFERENCES students(id),
        FOREIGN KEY(subject_id) REFERENCES subjects(id)
    )
    """)

    conn.commit()
    conn.close()


create_tables()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_students():
    return fetch("SELECT * FROM students ORDER BY roll_no")


def get_subjects():
    return fetch("SELECT * FROM subjects ORDER BY subject_name")


def student_options():
    df = get_students()
    return {
        f"{row['roll_no']} - {row['name']}": int(row['id'])
        for _, row in df.iterrows()
    }


def subject_options():
    df = get_subjects()
    return {
        f"{row['subject_name']} ({row['subject_code'] or 'No Code'})":
        int(row['id'])
        for _, row in df.iterrows()
    }


def calculate_grade(percentage):
    if percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    else:
        return "F"


def download_csv(df, filename):
    st.download_button(
        "⬇️ Download CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv"
    )


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:
    st.markdown("# 🎓 Mashal Uni")
    st.caption("STUDENT MANAGEMENT SYSTEM")
    st.divider()

    menu = st.radio(
        "MAIN MENU",
        [
            "Dashboard",
            "Students",
            "Subjects",
            "Attendance",
            "Results",
            "Reports",
            "Settings"
        ],
        key="menu"
    )

    st.divider()

    st.markdown("### 👨‍💻 Developer")
    st.write("Mashal Khan")
    st.caption("AI Student | Python Developer")

    st.divider()
    st.caption("Version 2.0")


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">Smart Student Management</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">University Management Dashboard | Academic Session 2026</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# DASHBOARD
# ==========================================

if menu == "Dashboard":

    students = get_students()
    subjects = get_subjects()

    total_students = len(students)
    total_subjects = len(subjects)

    attendance = fetch("""
        SELECT
        COUNT(*) AS total,
        SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) AS present
        FROM attendance
    """)

    total_attendance = int(attendance.iloc[0]["total"] or 0)
    present_count = int(attendance.iloc[0]["present"] or 0)

    attendance_percentage = (
        round(present_count / total_attendance * 100, 1)
        if total_attendance else 0
    )

    total_results = len(fetch("SELECT id FROM results"))

    st.subheader("📊 Dashboard Overview")
    st.caption("Welcome back! Here is your academic overview.")

    c1, c2, c3, c4 = st.columns(4)

    cards = [
        (c1, "👨‍🎓 Total Students", total_students),
        (c2, "📚 Total Subjects", total_subjects),
        (c3, "📅 Attendance", f"{attendance_percentage}%"),
        (c4, "📝 Total Results", total_results)
    ]

    for col, title, value in cards:
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-title">{title}</div>
                <div class="stat-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([2, 1])

    with left:
        st.subheader("📈 Academic Performance")

        result_data = fetch("""
            SELECT subject_id, AVG(percentage) AS average
            FROM results
            GROUP BY subject_id
        """)

        if not result_data.empty:
            chart_data = fetch("""
                SELECT s.subject_name,
                AVG(r.percentage) AS Average
                FROM results r
                JOIN subjects s ON r.subject_id = s.id
                GROUP BY s.id
            """)
            st.bar_chart(
                chart_data.set_index("subject_name")
            )
        else:
            st.info("Add student results to view academic performance.")

    with right:
        st.subheader("⚡ Quick Actions")

        if st.button("👨‍🎓 Manage Students", use_container_width=True):
            st.session_state["menu"] = "Students"
            st.rerun()

        if st.button("📚 Manage Subjects", use_container_width=True):
            st.session_state["menu"] = "Subjects"
            st.rerun()

        if st.button("📅 Mark Attendance", use_container_width=True):
            st.session_state["menu"] = "Attendance"
            st.rerun()

        if st.button("📝 Add Results", use_container_width=True):
            st.session_state["menu"] = "Results"
            st.rerun()

    st.divider()
    st.subheader("🕒 Recent Students")

    if not students.empty:
        st.dataframe(
            students[["roll_no", "name", "department", "semester"]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No students registered yet.")

    st.caption("© 2026 Smart Student Management System | Developed by Mashal Khan")


# ==========================================
# STUDENTS MANAGEMENT
# ==========================================

elif menu == "Students":

    st.header("👨‍🎓 Student Management")

    tab1, tab2, tab3 = st.tabs([
        "➕ Add Student",
        "📋 All Students",
        "✏️ Edit / Delete"
    ])

    with tab1:
        st.subheader("Register New Student")

        with st.form("add_student_form", clear_on_submit=True):

            c1, c2 = st.columns(2)

            roll_no = c1.text_input("Roll Number *")
            name = c2.text_input("Student Name *")

            father = c1.text_input("Father Name")
            department = c2.text_input("Department")

            semester = c1.selectbox(
                "Semester",
                ["1st", "2nd", "3rd", "4th", "5th",
                 "6th", "7th", "8th"]
            )

            email = c2.text_input("Email")

            submitted = st.form_submit_button(
                "➕ Register Student",
                use_container_width=True
            )

            if submitted:
                if not roll_no.strip() or not name.strip():
                    st.error("Roll number and student name are required.")
                else:
                    try:
                        execute("""
                            INSERT INTO students
                            (roll_no, name, father_name, department,
                             semester, email)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            roll_no.strip(),
                            name.strip(),
                            father,
                            department,
                            semester,
                            email
                        ))
                        st.success("Student registered successfully!")
                        st.rerun()

                    except sqlite3.IntegrityError:
                        st.error("This roll number already exists.")

    with tab2:
        st.subheader("All Registered Students")

        df = get_students()

        search = st.text_input(
            "🔍 Search by name or roll number",
            key="student_search"
        )

        if search:
            df = df[
                df["name"].str.contains(search, case=False, na=False)
                | df["roll_no"].str.contains(search, case=False, na=False)
            ]

        st.write(f"Total Students: {len(df)}")

        st.dataframe(
            df.drop(columns=["id"]),
            use_container_width=True,
            hide_index=True
        )

        download_csv(df, "students.csv")

    with tab3:
        df = get_students()

        if not df.empty:
            options = {
                f"{row['roll_no']} - {row['name']}": int(row["id"])
                for _, row in df.iterrows()
            }

            selected = st.selectbox(
                "Select Student",
                list(options.keys())
            )

            student_id = options[selected]
            student = df[df["id"] == student_id].iloc[0]

            with st.form("edit_student_form"):
                new_roll = st.text_input(
                    "Roll Number",
                    value=student["roll_no"]
                )
                new_name = st.text_input(
                    "Name",
                    value=student["name"]
                )
                new_father = st.text_input(
                    "Father Name",
                    value=student["father_name"] or ""
                )
                new_department = st.text_input(
                    "Department",
                    value=student["department"] or ""
                )
                new_semester = st.text_input(
                    "Semester",
                    value=student["semester"] or ""
                )
                new_email = st.text_input(
                    "Email",
                    value=student["email"] or ""
                )

                update = st.form_submit_button(
                    "💾 Update Student",
                    use_container_width=True
                )

                if update:
                    if not new_roll.strip() or not new_name.strip():
                        st.error("Roll number and name are required.")
                    else:
                        try:
                            execute("""
                                UPDATE students SET
                                roll_no=?, name=?, father_name=?,
                                department=?, semester=?, email=?
                                WHERE id=?
                            """, (
                                new_roll.strip(), new_name.strip(),
                                new_father, new_department,
                                new_semester, new_email, student_id
                            ))
                            st.success("Student updated!")
                            st.rerun()
                        except sqlite3.IntegrityError:
                            st.error("This roll number is already in use.")

            st.divider()

            if st.button("🗑️ Delete Selected Student"):
                execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
                execute("DELETE FROM results WHERE student_id=?", (student_id,))
                execute("DELETE FROM students WHERE id=?", (student_id,))
                st.success("Student deleted successfully!")
                st.rerun()

        else:
            st.info("No students available.")


# ==========================================
# SUBJECT MANAGEMENT
# ==========================================

elif menu == "Subjects":

    st.header("📚 Subject Management")

    tab1, tab2, tab3 = st.tabs([
        "➕ Add Subject",
        "📋 All Subjects",
        "✏️ Edit / Delete"
    ])

    with tab1:
        st.subheader("Add New Subject")

        with st.form("add_subject_form", clear_on_submit=True):

            code = st.text_input("Subject Code")
            subject_name = st.text_input("Subject Name *")
            teacher = st.text_input("Teacher Name")

            semester = st.selectbox(
                "Semester",
                ["1st", "2nd", "3rd", "4th",
                 "5th", "6th", "7th", "8th"]
            )

            submitted = st.form_submit_button(
                "➕ Add Subject",
                use_container_width=True
            )

            if submitted:
                if not subject_name.strip():
                    st.error("Subject name is required.")
                else:
                    try:
                        execute("""
                            INSERT INTO subjects
                            (subject_code, subject_name, teacher_name, semester)
                            VALUES (?, ?, ?, ?)
                        """, (
                            code.strip() or None,
                            subject_name.strip(),
                            teacher,
                            semester
                        ))
                        st.success("Subject added successfully!")
                        st.rerun()

                    except sqlite3.IntegrityError:
                        st.error("This subject code already exists.")

    with tab2:
        st.subheader("All Subjects")

        df = get_subjects()

        st.write(f"Total Subjects: {len(df)}")

        st.dataframe(
            df.drop(columns=["id"]),
            use_container_width=True,
            hide_index=True
        )

        download_csv(df, "subjects.csv")

    with tab3:
        df = get_subjects()

        if not df.empty:

            options = {
                f"{row['subject_name']} - {row['subject_code'] or 'No Code'}":
                int(row["id"])
                for _, row in df.iterrows()
            }

            selected = st.selectbox(
                "Select Subject",
                list(options.keys())
            )

            subject_id = options[selected]
            subject = df[df["id"] == subject_id].iloc[0]

            with st.form("edit_subject_form"):

                new_code = st.text_input(
                    "Subject Code",
                    value=subject["subject_code"] or ""
                )

                new_name = st.text_input(
                    "Subject Name",
                    value=subject["subject_name"]
                )

                new_teacher = st.text_input(
                    "Teacher Name",
                    value=subject["teacher_name"] or ""
                )

                new_semester = st.text_input(
                    "Semester",
                    value=subject["semester"] or ""
                )

                update = st.form_submit_button("💾 Update Subject")

                if update:
                    if not new_name.strip():
                        st.error("Subject name is required.")
                    else:
                        try:
                            execute("""
                                UPDATE subjects SET
                                subject_code=?, subject_name=?,
                                teacher_name=?, semester=?
                                WHERE id=?
                            """, (
                                new_code.strip() or None,
                                new_name.strip(),
                                new_teacher,
                                new_semester,
                                subject_id
                            ))
                            st.success("Subject updated!")
                            st.rerun()
                        except sqlite3.IntegrityError:
                            st.error("This subject code already exists.")

            st.divider()

            if st.button("🗑️ Delete Selected Subject"):
                execute("DELETE FROM attendance WHERE subject_id=?", (subject_id,))
                execute("DELETE FROM results WHERE subject_id=?", (subject_id,))
                execute("DELETE FROM subjects WHERE id=?", (subject_id,))
                st.success("Subject deleted!")
                st.rerun()

        else:
            st.info("Add a subject first.")


# ==========================================
# ATTENDANCE MANAGEMENT
# ==========================================

elif menu == "Attendance":

    st.header("📅 Attendance Management")

    students = student_options()
    subjects = subject_options()

    tab1, tab2 = st.tabs([
        "➕ Mark Attendance",
        "📋 Attendance Records"
    ])

    with tab1:

        if not students or not subjects:
            st.warning("Please add students and subjects first.")

        else:
            with st.form("attendance_form"):

                student = st.selectbox(
                    "Select Student",
                    list(students.keys())
                )

                subject = st.selectbox(
                    "Select Subject",
                    list(subjects.keys())
                )

                attendance_date = st.date_input(
                    "Attendance Date",
                    value=date.today()
                )

                status = st.radio(
                    "Attendance Status",
                    ["Present", "Absent"],
                    horizontal=True
                )

                submitted = st.form_submit_button(
                    "💾 Save Attendance",
                    use_container_width=True
                )

                if submitted:

                    student_id = students[student]
                    subject_id = subjects[subject]
                    date_value = attendance_date.isoformat()

                    existing = fetch("""
                        SELECT id FROM attendance
                        WHERE student_id=? AND subject_id=? AND date=?
                    """, (student_id, subject_id, date_value))

                    if not existing.empty:
                        execute("""
                            UPDATE attendance SET status=?
                            WHERE student_id=? AND subject_id=? AND date=?
                        """, (
                            status, student_id, subject_id, date_value
                        ))
                        st.success("Attendance updated successfully!")
                    else:
                        execute("""
                            INSERT INTO attendance
                            (student_id, subject_id, date, status)
                            VALUES (?, ?, ?, ?)
                        """, (
                            student_id, subject_id,
                            date_value, status
                        ))
                        st.success("Attendance saved successfully!")

                    st.rerun()

    with tab2:

        df = fetch("""
            SELECT
                s.roll_no AS Roll_Number,
                s.name AS Student,
                sub.subject_name AS Subject,
                a.date AS Date,
                a.status AS Status
            FROM attendance a
            JOIN students s ON a.student_id=s.id
            JOIN subjects sub ON a.subject_id=sub.id
            ORDER BY a.date DESC
        """)

        if not df.empty:
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            download_csv(df, "attendance_report.csv")

            st.divider()

            if st.button("🗑️ Delete All Attendance"):
                execute("DELETE FROM attendance")
                st.success("Attendance records deleted.")
                st.rerun()
        else:
            st.info("No attendance records available.")


# ==========================================
# RESULTS MANAGEMENT
# ==========================================

elif menu == "Results":

    st.header("📝 Results Management")

    students = student_options()
    subjects = subject_options()

    tab1, tab2 = st.tabs([
        "➕ Add Result",
        "📋 All Results"
    ])

    with tab1:

        if not students or not subjects:
            st.warning("Please add students and subjects first.")

        else:
            with st.form("result_form"):

                student = st.selectbox(
                    "Select Student",
                    list(students.keys())
                )

                subject = st.selectbox(
                    "Select Subject",
                    list(subjects.keys())
                )

                exam = st.selectbox(
                    "Exam Type",
                    ["Quiz", "Assignment", "Mid Term", "Final Term", "Lab"]
                )

                total_marks = st.number_input(
                    "Total Marks",
                    min_value=1.0,
                    value=100.0
                )

                obtained_marks = st.number_input(
                    "Obtained Marks",
                    min_value=0.0,
                    value=0.0
                )

                submitted = st.form_submit_button(
                    "💾 Save Result",
                    use_container_width=True
                )

                if submitted:

                    if obtained_marks > total_marks:
                        st.error("Obtained marks cannot exceed total marks.")

                    else:
                        percentage = (
                            obtained_marks / total_marks
                        ) * 100

                        grade = calculate_grade(percentage)

                        execute("""
                            INSERT INTO results
                            (student_id, subject_id, exam_name,
                             total_marks, obtained_marks, percentage, grade)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (
                            students[student],
                            subjects[subject],
                            exam,
                            total_marks,
                            obtained_marks,
                            round(percentage, 2),
                            grade
                        ))

                        st.success(
                            f"Result saved! Percentage: {percentage:.2f}% | Grade: {grade}"
                        )
                        st.rerun()

    with tab2:

        df = fetch("""
            SELECT
                s.roll_no AS Roll_Number,
                s.name AS Student,
                sub.subject_name AS Subject,
                r.exam_name AS Exam,
                r.total_marks AS Total_Marks,
                r.obtained_marks AS Obtained_Marks,
                r.percentage AS Percentage,
                r.grade AS Grade
            FROM results r
            JOIN students s ON r.student_id=s.id
            JOIN subjects sub ON r.subject_id=sub.id
            ORDER BY s.roll_no
        """)

        if not df.empty:

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            download_csv(df, "results_report.csv")

        else:
            st.info("No results available.")


# ==========================================
# REPORTS
# ==========================================

elif menu == "Reports":

    st.header("📊 Academic Reports")

    tab1, tab2, tab3 = st.tabs([
        "👨‍🎓 Student Report",
        "📚 Subject Report",
        "📅 Attendance Report"
    ])

    with tab1:

        df = fetch("""
            SELECT
                s.roll_no AS Roll_Number,
                s.name AS Student,
                COUNT(r.id) AS Total_Exams,
                ROUND(AVG(r.percentage), 2) AS Average_Percentage
            FROM students s
            LEFT JOIN results r ON s.id=r.student_id
            GROUP BY s.id
        """)

        st.subheader("Student Performance Report")
        st.dataframe(df, use_container_width=True, hide_index=True)
        download_csv(df, "student_performance.csv")

    with tab2:

        df = fetch("""
            SELECT
                sub.subject_name AS Subject,
                sub.teacher_name AS Teacher,
                COUNT(r.id) AS Total_Results,
                ROUND(AVG(r.percentage), 2) AS Average_Percentage
            FROM subjects sub
            LEFT JOIN results r ON sub.id=r.subject_id
            GROUP BY sub.id
        """)

        st.subheader("Subject Performance Report")
        st.dataframe(df, use_container_width=True, hide_index=True)
        download_csv(df, "subject_performance.csv")

    with tab3:

        df = fetch("""
            SELECT
                s.roll_no AS Roll_Number,
                s.name AS Student,
                sub.subject_name AS Subject,
                COUNT(a.id) AS Total_Classes,
                SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END)
                    AS Present,
                SUM(CASE WHEN a.status='Absent' THEN 1 ELSE 0 END)
                    AS Absent
            FROM attendance a
            JOIN students s ON a.student_id=s.id
            JOIN subjects sub ON a.subject_id=sub.id
            GROUP BY s.id, sub.id
        """)

        if not df.empty:
            df["Attendance_Percentage"] = (
                df["Present"] / df["Total_Classes"] * 100
            ).round(2)

        st.subheader("Attendance Report")
        st.dataframe(df, use_container_width=True, hide_index=True)
        download_csv(df, "attendance_report.csv")


# ==========================================
# SETTINGS
# ==========================================

elif menu == "Settings":

    st.header("⚙️ Application Settings")

    st.subheader("🎓 System Information")

    st.write("**Application:** Smart Student Management System")
    st.write("**Developer:** Mashal Khan")
    st.write("**Database:** SQLite")
    st.write("**Academic Session:** 2026")
    st.write("**Version:** 2.0")

    st.divider()

    st.subheader("💾 Database Information")

    st.success(f"Database file: {DB_NAME}")

    st.caption(
        "Your students, subjects, attendance and results "
        "are stored locally in SQLite."
    )

    st.warning(
        "Keep a backup of your database before making major changes."
    )

    if st.button("🔄 Refresh Application"):
        st.rerun()

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "© 2026 Smart Student Management System | Developed by Mashal Khan"
)
