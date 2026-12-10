import base64
from pathlib import Path
import pandas as pd
import streamlit as st

# ==================================================
# PAGE CONFIGURATION
# ==================================================
st.set_page_config(
    page_title="Student Grade Manager",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# BACKGROUND STYLING (LOCAL IMAGE OR FALLBACK GRADIENT)
# ==================================================
def get_base64_image(image_path: str) -> str | None:
    """Encode a local image file to base64 if it exists."""
    path = Path(image_path)
    if path.exists() and path.is_file():
        return base64.b64encode(path.read_bytes()).decode("utf-8")
    return None


def apply_education_background(local_image_path: str = "education_bg.jpg") -> None:
    """
    Applies an education-themed background to the Streamlit app.
    Place an education/books/library image at `local_image_path` (e.g., `education_bg.jpg`)
    in your project folder; falls back cleanly to a subtle academic gradient if not found.
    """
    encoded_img = get_base64_image(local_image_path)

    if encoded_img:
        bg_layer = (
            f'linear-gradient(rgba(248, 250, 252, 0.88), rgba(241, 245, 249, 0.90)), '
            f'url("data:image/jpeg;base64,{encoded_img}")'
        )
    else:
        # Subtle academic gradient fallback when no local image is placed yet
        bg_layer = (
            "radial-gradient(circle at top right, rgba(37, 99, 235, 0.12), transparent 45%), "
            "linear-gradient(135deg, #f8fafc 0%, #eef2ff 50%, #f1f5f9 100%)"
        )

    st.markdown(
        f"""
        <style>
            .stApp {{
                background-image: {bg_layer};
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
            }}

            [data-testid="stSidebar"] {{
                background-color: rgba(255, 255, 255, 0.92);
                backdrop-filter: blur(8px);
            }}

            [data-testid="stMetric"] {{
                background-color: rgba(255, 255, 255, 0.88);
                padding: 14px 18px;
                border-radius: 12px;
                border: 1px solid rgba(148, 163, 184, 0.35);
                box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
            }}

            .stDataFrame, [data-testid="stExpander"] {{
                background-color: rgba(255, 255, 255, 0.90);
                border-radius: 12px;
                padding: 6px;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


apply_education_background("education_bg.jpg")


# ==================================================
# CORE BUSINESS LOGIC (FROM ORIGINAL PROGRAM)
# ==================================================
def calculate_grade(marks: float) -> str:
    if 90 <= marks <= 100:
        return "Grade A"
    elif 80 <= marks < 90:
        return "Grade B"
    elif 70 <= marks < 80:
        return "Grade C"
    elif 60 <= marks < 70:
        return "Grade D"
    else:
        return "Grade E"


def validate_student_input(name: str, marks: float) -> tuple[bool, str]:
    if not name or not name.strip():
        return False, "Error: Student name cannot be empty."
    if not (0 <= marks <= 100):
        return False, "Error: Marks must be between 0 and 100."
    return True, ""


# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================
if "students" not in st.session_state:
    st.session_state.students = []


# ==================================================
# SIDEBAR: ADD STUDENT & RECORD MANAGEMENT
# ==================================================
with st.sidebar:
    st.header("➕ Add Student Record")
    st.caption("Enter student details below to compute their grade automatically.")

    with st.form("student_entry_form", clear_on_submit=True):
        student_name = st.text_input(
            "Student Name",
            placeholder="e.g., Ananya Sharma",
        )
        student_marks = st.number_input(
            "Student Marks (0 - 100)",
            min_value=0.0,
            max_value=100.0,
            value=75.0,
            step=0.5,
            format="%.2f",
        )
        submitted = st.form_submit_button("Add Student", use_container_width=True, type="primary")

        if submitted:
            clean_name = student_name.strip()
            is_valid, error_msg = validate_student_input(clean_name, student_marks)
            if not is_valid:
                st.error(error_msg)
            else:
                grade = calculate_grade(student_marks)
                st.session_state.students.append(
                    {
                        "Student Name": clean_name,
                        "Marks": round(float(student_marks), 2),
                        "Grade": grade,
                    }
                )
                st.success(f"Added **{clean_name}** ({grade})")

    st.divider()

    # Grading Scale Reference Card
    with st.expander("📋 Grading Scale Reference", expanded=True):
        st.markdown(
            """
            | Marks Range | Assigned Grade |
            | :--- | :--- |
            | **90 – 100** | Grade A |
            | **80 – 89.99** | Grade B |
            | **70 – 79.99** | Grade C |
            | **60 – 69.99** | Grade D |
            | **Below 60** | Grade E |
            """
        )

    st.divider()

    # Utility Actions
    col_sample, col_clear = st.columns(2)
    with col_sample:
        if st.button("Load Sample", use_container_width=True):
            sample_data = [
                ("Aarav Patel", 94.5),
                ("Meera Nair", 84.0),
                ("Rohan Verma", 73.5),
                ("Sneha Reddy", 65.0),
                ("Kabir Das", 54.0),
            ]
            for s_name, s_marks in sample_data:
                st.session_state.students.append(
                    {
                        "Student Name": s_name,
                        "Marks": s_marks,
                        "Grade": calculate_grade(s_marks),
                    }
                )
            st.rerun()

    with col_clear:
        if st.button("Clear All", use_container_width=True):
            st.session_state.students = []
            st.rerun()


# ==================================================
# MAIN DASHBOARD AREA
# ==================================================
st.title("🎓 Student Grade Manager")
st.markdown("Manage student scores, automate grade evaluation, and analyze class performance.")
st.divider()

students = st.session_state.students

if not students:
    st.info(
        "No student records added yet. Use the **Add Student Record** form in the left sidebar "
        "(or click **Load Sample**) to generate the Student Grade Report."
    )
else:
    df = pd.DataFrame(students)

    # Calculate performance summary
    highest_marks = df["Marks"].max()
    lowest_marks = df["Marks"].min()
    average_marks = df["Marks"].mean()
    total_count = len(df)

    # --------------------------------------------------
    # PERFORMANCE SUMMARY KPI CARDS
    # --------------------------------------------------
    st.subheader("📊 Student Performance Summary")
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    kpi1.metric(label="Total Students", value=f"{total_count}")
    kpi2.metric(label="Highest Marks", value=f"{highest_marks:.2f}")
    kpi3.metric(label="Lowest Marks", value=f"{lowest_marks:.2f}")
    kpi4.metric(label="Average Marks", value=f"{average_marks:.2f}")

    st.divider()

    # --------------------------------------------------
    # GRADE REPORT TABLE & DISTRIBUTION CHART
    # --------------------------------------------------
    table_col, chart_col = st.columns([3, 2], gap="large")

    with table_col:
        st.subheader("📑 Student Grade Report")

        # Filter by Grade
        all_grades = ["All Grades", "Grade A", "Grade B", "Grade C", "Grade D", "Grade E"]
        selected_grade = st.selectbox("Filter by Grade", all_grades)

        filtered_df = df if selected_grade == "All Grades" else df[df["Grade"] == selected_grade]

        # Color badge styling for grades
        def style_grade(val: str) -> str:
            colors = {
                "Grade A": "background-color: #d1fae5; color: #065f46; font-weight: bold;",
                "Grade B": "background-color: #dbeafe; color: #1e40af; font-weight: bold;",
                "Grade C": "background-color: #fef3c7; color: #92400e; font-weight: bold;",
                "Grade D": "background-color: #ffedd5; color: #9a3412; font-weight: bold;",
                "Grade E": "background-color: #fee2e2; color: #991b1b; font-weight: bold;",
            }
            return colors.get(val, "")

        styled_df = (
            filtered_df.style
            .format({"Marks": "{:.2f}"})
            .map(style_grade, subset=["Grade"])
        )

        st.dataframe(styled_df, use_container_width=True, hide_index=True)

        # Download CSV Report
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Grade Report (CSV)",
            data=csv_data,
            file_name="student_grade_report.csv",
            mime="text/csv",
        )

    with chart_col:
        st.subheader("📈 Grade Distribution")
        grade_order = ["Grade A", "Grade B", "Grade C", "Grade D", "Grade E"]
        grade_counts = (
            df["Grade"]
            .value_counts()
            .reindex(grade_order, fill_value=0)
            .rename_axis("Grade")
            .reset_index(name="Students")
        )
        st.bar_chart(grade_counts.set_index("Grade"), color="#2563eb")

    # --------------------------------------------------
    # INDIVIDUAL RECORD DELETION
    # --------------------------------------------------
    with st.expander("🗑️ Manage / Remove Individual Records"):
        student_options = [f"{idx + 1}. {row['Student Name']} ({row['Marks']:.2f} - {row['Grade']})" for idx, row in enumerate(students)]
        record_to_delete = st.selectbox("Select a student record to remove", student_options)
        if st.button("Remove Selected Student", type="secondary"):
            remove_idx = student_options.index(record_to_delete)
            removed_student = st.session_state.students.pop(remove_idx)
            st.warning(f"Removed **{removed_student['Student Name']}**.")
            st.rerun()