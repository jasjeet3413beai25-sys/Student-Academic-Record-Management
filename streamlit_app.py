
import streamlit as st
import sqlite3

# ---------------- DATABASE CONNECTION ----------------

conn = sqlite3.connect("student_records.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    semester INTEGER NOT NULL,
    email TEXT,
    marks REAL NOT NULL
)
""")

conn.commit()

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Student Academic Record Management",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Academic Record Management")
st.write("Manage student academic records using CRUD operations.")

# ---------------- DASHBOARD ----------------

cursor.execute("SELECT COUNT(*) FROM students")
total_students = cursor.fetchone()[0]

cursor.execute("SELECT AVG(marks) FROM students")
average_marks = cursor.fetchone()[0]

cursor.execute("SELECT MAX(marks) FROM students")
highest_marks = cursor.fetchone()[0]

col1, col2, col3 = st.columns(3)

col1.metric("Total Students", total_students)
col2.metric(
    "Average Marks",
    f"{average_marks:.2f}" if average_marks is not None else "0.00"
)
col3.metric(
    "Highest Marks",
    f"{highest_marks:.2f}" if highest_marks is not None else "0.00"
)

st.divider()

# ---------------- MENU ----------------

menu = st.sidebar.selectbox(
    "Select Operation",
    ["Add Student", "View Students", "Update Student", "Delete Student"]
)

# ---------------- CREATE ----------------

if menu == "Add Student":

    st.header("➕ Add New Student")

    with st.form("add_student_form"):

        roll_no = st.text_input("Roll Number")
        name = st.text_input("Student Name")
        department = st.selectbox(
            "Department", ["CSE", "IT", "ECE", "ME", "Civil"]
        )
        semester = st.number_input(
            "Semester", min_value=1, max_value=8, step=1
        )
        email = st.text_input("Email")
        marks = st.number_input(
            "Marks", min_value=0.0, max_value=100.0, step=0.5
        )

        submit = st.form_submit_button("Add Student")

        if submit:

            if roll_no.strip() == "" or name.strip() == "":
                st.error("Roll Number and Name are required.")

            else:
                try:
                    cursor.execute("""
                    INSERT INTO students
                    (roll_no, name, department, semester, email, marks)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        roll_no.strip(),
                        name.strip(),
                        department,
                        semester,
                        email.strip(),
                        marks
                    ))

                    conn.commit()
                    st.success("Student added successfully!")

                except sqlite3.IntegrityError:
                    st.error("This Roll Number already exists.")

# ---------------- READ ----------------

elif menu == "View Students":

    st.header("📋 All Student Records")

    search = st.text_input("Search by Name or Roll Number")

    cursor.execute("""
    SELECT * FROM students
    WHERE name LIKE ? OR roll_no LIKE ?
    ORDER BY id
    """, (f"%{search}%", f"%{search}%"))

    records = cursor.fetchall()

    if records:

        st.dataframe(
            [
                {
                    "ID": r[0],
                    "Roll Number": r[1],
                    "Name": r[2],
                    "Department": r[3],
                    "Semester": r[4],
                    "Email": r[5],
                    "Marks": r[6]
                }
                for r in records
            ],
            use_container_width=True,
            hide_index=True
        )

        st.success(f"{len(records)} student record(s) found.")

    else:
        st.info("No student records found.")

# ---------------- UPDATE ----------------

elif menu == "Update Student":

    st.header("✏️ Update Student Details")

    cursor.execute("SELECT id, roll_no, name FROM students")
    students = cursor.fetchall()

    if students:

        selected = st.selectbox(
            "Select Student",
            students,
            format_func=lambda x: f"{x[1]} - {x[2]}"
        )

        student_id = selected[0]

        cursor.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,)
        )
        student = cursor.fetchone()

        with st.form(f"update_form_{student_id}"):

            roll_no = st.text_input("Roll Number", value=student[1])
            name = st.text_input("Name", value=student[2])

            departments = ["CSE", "IT", "ECE", "ME", "Civil"]

            department = st.selectbox(
                "Department",
                departments,
                index=departments.index(student[3])
            )

            semester = st.number_input(
                "Semester",
                min_value=1,
                max_value=8,
                value=student[4]
            )

            email = st.text_input("Email", value=student[5] or "")

            marks = st.number_input(
                "Marks",
                min_value=0.0,
                max_value=100.0,
                value=float(student[6])
            )

            update = st.form_submit_button("Update Record")

            if update:

                if roll_no.strip() == "" or name.strip() == "":
                    st.error("Roll Number and Name are required.")

                else:
                    try:
                        cursor.execute("""
                        UPDATE students
                        SET roll_no=?, name=?, department=?,
                            semester=?, email=?, marks=?
                        WHERE id=?
                        """, (
                            roll_no.strip(),
                            name.strip(),
                            department,
                            semester,
                            email.strip(),
                            marks,
                            student_id
                        ))

                        conn.commit()
                        st.success("Student record updated successfully!")

                    except sqlite3.IntegrityError:
                        st.error("This Roll Number already exists.")

    else:
        st.info("No students available to update.")

# ---------------- DELETE ----------------

elif menu == "Delete Student":

    st.header("🗑️ Delete Student Record")

    cursor.execute("SELECT id, roll_no, name FROM students")
    students = cursor.fetchall()

    if students:

        selected = st.selectbox(
            "Select Student to Delete",
            students,
            format_func=lambda x: f"{x[1]} - {x[2]}"
        )

        st.warning(
            f"You selected: {selected[2]} ({selected[1]})"
        )

        confirm = st.checkbox("I confirm that I want to delete this record.")

        if st.button("Delete Student", type="primary"):

            if confirm:

                cursor.execute(
                    "DELETE FROM students WHERE id = ?",
                    (selected[0],)
                )

                conn.commit()
                st.success("Student record deleted successfully!")

            else:
                st.error("Please confirm before deleting.")

    else:
        st.info("No student records available to delete.")

# ---------------- FOOTER ----------------

st.divider()
st.caption("Student Academic Record Management | Python + SQLite + Streamlit")

conn.close()
