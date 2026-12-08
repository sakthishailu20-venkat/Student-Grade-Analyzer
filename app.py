
import streamlit as st
import pandas as pd
import os

# Application settings
DATA_FILE = "students.csv"

SUBJECTS = [
    "Subject 1",
    "Subject 2",
    "Subject 3",
    "Subject 4",
    "Subject 5"
]

# Load existing student records
def load_students():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return pd.DataFrame()


# Calculate grade
def calculate_grade(average):
    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    else:
        return "F"


# Page configuration
st.set_page_config(
    page_title="Student Grade Analyzer Pro",
    page_icon="🎓",
    layout="wide"
)

# Sidebar navigation
st.sidebar.title("🎓 Grade Analyzer")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Student",
        "Student Records",
        "Delete Student",
        "Edit Student",
        "Performance Analysis"
    ]
)


# Dashboard
if page == "Dashboard":

    st.title("🎓 Student Grade Analyzer Pro")
    st.write("Welcome to your academic performance dashboard.")

    students = load_students()

    if students.empty:
        st.info("No student data available. Add students to view analytics.")

    else:
        total_students = len(students)
        class_average = students["Average"].mean()

        passed_students = len(
            students[students["Status"] == "PASS"]
        )

        pass_rate = (passed_students / total_students) * 100

        topper = students.loc[students["Total"].idxmax()]

        st.subheader("Class Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Students", total_students)

        col2.markdown(
            f"### {class_average:.2f}%"
        )
        col2.caption("Class Average")

        col3.markdown(
            f"### {pass_rate:.1f}%"
        )
        col3.caption("Pass Rate")

        col4.metric("Topper", topper["Name"])

        st.divider()

        st.subheader("🏆 Top Performing Student")

        st.write(f"**Name:** {topper['Name']}")
        st.write(f"**Roll Number:** {topper['Roll Number']}")
        st.write(f"**Total Marks:** {topper['Total']}/500")
        st.write(f"**Grade:** {topper['Grade']}")

        st.divider()

        st.subheader("📊 Grade Distribution")

        grade_counts = students["Grade"].value_counts()

        st.bar_chart(grade_counts)


# Add Student
elif page == "Add Student":

    st.title("➕ Add New Student")
    st.write("Enter student details and subject marks.")

    with st.form("student_form"):

        name = st.text_input("Student Name")
        roll_no = st.text_input("Roll Number")

        st.subheader("Enter Subject Marks")

        marks = []

        columns = st.columns(5)

        for i, subject in enumerate(SUBJECTS):
            with columns[i]:
                mark = st.number_input(
                    subject,
                    min_value=0,
                    max_value=100,
                    value=None,
                    step=1
                )
                marks.append(mark)

        submitted = st.form_submit_button("Save Student")

        if submitted:

            if not name.strip() or not roll_no.strip():
                st.error("Please enter all student details.")

            elif not all(char.isalpha() or char.isspace() for char in name.strip()):
                st.error("Student name should contain only letters and spaces.")

            elif any(mark is None for mark in marks):
                st.error("Please enter marks for all 5 subjects.")



            else:
                students = load_students()

                if (
                    not students.empty
                    and roll_no in students["Roll Number"].astype(str).values
                ):
                    st.error("This roll number already exists.")

                else:
                    total = sum(marks)
                    average = total / len(marks)
                    grade = calculate_grade(average)

                    status = (
                        "PASS"
                        if all(mark >= 35 for mark in marks)
                        else "FAIL"
                    )

                    new_student = {
                        "Name": name,
                        "Roll Number": roll_no,
                        "Total": total,
                        "Average": round(average, 2),
                        "Grade": grade,
                        "Status": status
                    }

                    for i, subject in enumerate(SUBJECTS):
                        new_student[subject] = marks[i]

                    updated_students = pd.concat(
                        [students, pd.DataFrame([new_student])],
                        ignore_index=True
                    )

                    updated_students.to_csv(DATA_FILE, index=False)

                    st.success(f"Student {name} saved successfully!")
                    st.write(f"**Total Marks:** {total}/500")
                    st.write(f"**Average:** {average:.2f}%")
                    st.write(f"**Grade:** {grade}")
                    st.write(f"**Result:** {status}")



# Student Records
elif page == "Student Records":

    st.title("📋 Student Records")

    students = load_students()

    if students.empty:
        st.info("No student records available. Add a student first.")

    else:
        st.subheader("All Student Records")

        st.metric("Total Students", len(students))

        search = st.text_input(
            "🔍 Search by name or roll number"
        )

        if search:
            filtered_students = students[
                students["Name"].astype(str).str.contains(
                    search, case=False, na=False
                ) |
                students["Roll Number"].astype(str).str.contains(
                    search, case=False, na=False
                )
            ]
        else:
            filtered_students = students

        st.dataframe(
            filtered_students,
            use_container_width=True,
            hide_index=True
        )

        st.write(f"Showing {len(filtered_students)} student(s)")

        csv_data = filtered_students.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download Student Records",
            data=csv_data,
            file_name="student_records.csv",
            mime="text/csv"
        )

        # Individual Student Report
        st.divider()

        st.subheader("📄 Individual Student Report")

        roll_numbers = students["Roll Number"].astype(str).tolist()

        selected_roll = st.selectbox(
            "Select Student Roll Number",
            roll_numbers
        )

        selected_student = students[
            students["Roll Number"].astype(str) == selected_roll
        ].iloc[0]

        st.markdown("### Student Information")

        col1, col2 = st.columns(2)

        col1.write(f"**Name:** {selected_student['Name']}")
        col2.write(f"**Roll Number:** {selected_student['Roll Number']}")

        st.divider()

        st.markdown("### Academic Performance")

        col1, col2, col3, col4 = st.columns(4)

        col1.markdown(
    f"### {int(selected_student['Total'])}/500"
)
        col1.caption("Total Marks")

        col2.markdown(
    f"### {float(selected_student['Average']):.2f}%"
)
        col2.caption("Average")

        col3.metric(
            "Grade",
            selected_student["Grade"]
        )

        col4.metric(
            "Result",
            selected_student["Status"]
        )

        st.divider()

        st.markdown("### Subject-wise Marks")

        subject_report = pd.DataFrame({
            "Subject": SUBJECTS,
            "Marks Obtained": [
                selected_student[subject]
                for subject in SUBJECTS
            ],
            "Maximum Marks": [100] * len(SUBJECTS)
        })

        st.dataframe(
            subject_report,
            use_container_width=True,
            hide_index=True
        )

        # Download Individual Report
        report_csv = pd.DataFrame(
            [selected_student]
        ).to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Individual Report",
            data=report_csv,
            file_name=f"{selected_roll}_report.csv",
            mime="text/csv"
        )



# Edit Student
elif page == "Edit Student":

    st.title("✏️ Edit Student Details")

    students = load_students()

    if students.empty:
        st.info("No student records available.")

    else:
        roll_numbers = students["Roll Number"].astype(str).tolist()

        selected_roll = st.selectbox(
            "Select Student Roll Number",
            roll_numbers
        )

        student_index = students[
            students["Roll Number"].astype(str) == selected_roll
        ].index[0]

        selected_student = students.loc[student_index]

        st.subheader("Update Student Information")

        with st.form("edit_student_form"):

            name = st.text_input(
                "Student Name",
                value=str(selected_student["Name"])
            )

            st.write("### Subject Marks")

            cols = st.columns(5)
            updated_marks = []

            for i, subject in enumerate(SUBJECTS):
                with cols[i]:
                    mark = st.number_input(
                        subject,
                        min_value=0,
                        max_value=100,
                        value=int(selected_student[subject]),
                        step=1
                    )
                    updated_marks.append(mark)

            submitted = st.form_submit_button("Update Student")

            if submitted:

                if not name.strip():
                       st.error("Student name cannot be empty.")

                elif not all(char.isalpha() or char.isspace() for char in name.strip()):
                       st.error("Student name should contain only letters and spaces.")
                elif any(mark is None for mark in updated_marks):
                       st.error("Please enter marks for all 5 subjects.")
                
                else:
                    total = sum(updated_marks)
                    average = total / len(SUBJECTS)
                    grade = calculate_grade(average)

                    status = (
                        "PASS"
                        if all(mark >= 35 for mark in updated_marks)
                        else "FAIL"
                    )

                    students.loc[student_index, "Name"] = name.strip()
                    students.loc[student_index, "Total"] = total
                    students.loc[student_index, "Average"] = average
                    students.loc[student_index, "Grade"] = grade
                    students.loc[student_index, "Status"] = status

                    for i, subject in enumerate(SUBJECTS):
                        students.loc[student_index, subject] = updated_marks[i]

                    students.to_csv(DATA_FILE, index=False)

                    st.success("Student record updated successfully!")
                    st.rerun()


# Delete Student
elif page == "Delete Student":

    st.title("🗑️ Delete Student Record")

    students = load_students()

    if students.empty:
        st.info("No student records available.")

    else:
        roll_numbers = students["Roll Number"].astype(str).tolist()

        selected_roll = st.selectbox(
            "Select Student Roll Number",
            roll_numbers
        )

        selected_student = students[
            students["Roll Number"].astype(str) == selected_roll
        ].iloc[0]

        st.subheader("Student Details")

        st.write(f"**Name:** {selected_student['Name']}")
        st.write(f"**Roll Number:** {selected_student['Roll Number']}")
        st.write(f"**Total Marks:** {selected_student['Total']}/500")
        st.write(f"**Grade:** {selected_student['Grade']}")

        st.warning("Are you sure you want to delete this student record?")

        confirm = st.checkbox("I confirm that I want to delete this record.")

        if st.button("🗑️ Delete Student", disabled=not confirm):

            students = students[
                students["Roll Number"].astype(str) != selected_roll
            ]

            students.to_csv(DATA_FILE, index=False)

            st.success("Student record deleted successfully!")
            st.rerun()

# Performance Analysis
elif page == "Performance Analysis":

    st.title("📊 Performance Analysis")

    students = load_students()

    if students.empty:
        st.info("Add students first to view performance analysis.")

    else:
        st.subheader("📚 Subject-wise Average Marks")

        subject_averages = students[SUBJECTS].mean()

        st.bar_chart(subject_averages)

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("🏅 Grade Distribution")

            grade_counts = students["Grade"].value_counts()

            st.bar_chart(grade_counts)

        with col2:
            st.subheader("📈 Pass vs Fail")

            result_counts = students["Status"].value_counts()

            st.bar_chart(result_counts)

        st.divider()

        st.subheader("📋 Subject Performance Details")

        performance_table = pd.DataFrame({
            "Subject": SUBJECTS,
            "Average Marks": [
                round(students[subject].mean(), 2)
                for subject in SUBJECTS
            ],
            "Highest Marks": [
                students[subject].max()
                for subject in SUBJECTS
            ],
            "Lowest Marks": [
                students[subject].min()
                for subject in SUBJECTS
            ]
        })

        st.dataframe(
            performance_table,
            use_container_width=True,
            hide_index=True
        )
