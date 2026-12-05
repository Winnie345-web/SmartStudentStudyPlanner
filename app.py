import streamlit as st
from datetime import date, timedelta
import pandas as pd
import re

# ==========================================
# SMARTSTUDY AI
# Intelligent Student Study Planning Agent
# ==========================================

st.set_page_config(
    page_title="SmartStudy AI",
    page_icon="📚",
    layout="wide"
)

# ==========================================
# SESSION STATE
# ==========================================

if "plan" not in st.session_state:
    st.session_state.plan = []

if "completed" not in st.session_state:
    st.session_state.completed = set()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "student" not in st.session_state:
    st.session_state.student = "Student"

# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}

h1, h2, h3 {
    color: #17365d;
}

.stButton>button {
    background-color: #2457a7;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 18px;
}

.stButton>button:hover {
    background-color: #17365d;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# AI AGENT: PRIORITY CALCULATION
# ==========================================

def calculate_priority(difficulty, exam_date):

    difficulty_scores = {
        "Easy": 1,
        "Medium": 2,
        "Hard": 3
    }

    score = difficulty_scores.get(difficulty, 1)

    if exam_date:
        days_left = (exam_date - date.today()).days

        if days_left < 0:
            score += 1
        elif days_left <= 7:
            score += 5
        elif days_left <= 14:
            score += 4
        elif days_left <= 30:
            score += 3
        else:
            score += 1

    return score


# ==========================================
# READ STUDENT UNITS
# ==========================================

def read_units(text):

    units = []

    for line in text.strip().splitlines():

        if not line.strip():
            continue

        parts = [p.strip() for p in line.split("|")]

        if len(parts) < 2:
            continue

        name = parts[0]
        difficulty = parts[1].capitalize()

        if not name or difficulty not in ["Easy", "Medium", "Hard"]:
            continue

        exam_date = None

        if len(parts) >= 3 and parts[2]:
            try:
                exam_date = date.fromisoformat(parts[2])
            except ValueError:
                continue

        units.append({
            "name": name,
            "difficulty": difficulty,
            "exam_date": exam_date
        })

    return units


# ==========================================
# READ ASSIGNMENTS
# ==========================================

def read_tasks(text):

    tasks = []

    for line in text.strip().splitlines():

        if not line.strip():
            continue

        parts = [p.strip() for p in line.split("|", 1)]

        if len(parts) != 2 or not parts[0]:
            continue

        try:
            deadline = date.fromisoformat(parts[1])

            tasks.append({
                "name": parts[0],
                "deadline": deadline
            })

        except ValueError:
            continue

    return tasks


# ==========================================
# STUDY PLAN GENERATION
# ==========================================

def generate_plan(units, daily_hours):

    if not units:
        return []

    usage = {unit["name"]: 0 for unit in units}

    priorities = {
        unit["name"]: calculate_priority(
            unit["difficulty"],
            unit["exam_date"]
        )
        for unit in units
    }

    schedule = []

    for day_number in range(7):

        study_day = date.today() + timedelta(days=day_number)

        for hour in range(daily_hours):

            selected_unit = max(
                units,
                key=lambda unit: (
                    priorities[unit["name"]]
                    / (1 + usage[unit["name"]] * 0.4)
                )
            )

            usage[selected_unit["name"]] += 1

            schedule.append({
                "Date": study_day.strftime("%d %b %Y"),
                "Day": study_day.strftime("%A"),
                "Session": f"Session {hour + 1}",
                "Unit": selected_unit["name"],
                "Duration": "1 hour",
                "Priority": priorities[selected_unit["name"]]
            })

    return schedule


# ==========================================
# AI STUDY ASSISTANT
# ==========================================

def study_assistant(question, units, tasks):

    question = question.lower().strip()

    if not units:
        return (
            "Please enter your university units "
            "and generate a study plan first."
        )

    ranked_units = sorted(
        units,
        key=lambda unit: calculate_priority(
            unit["difficulty"],
            unit["exam_date"]
        ),
        reverse=True
    )

    # FIXED GREETING DETECTION
    # Word boundaries prevent "which" from being
    # mistaken for "hi".

    if re.search(r"\b(hello|hi|hey)\b", question):

        return (
            "Hello! Welcome to SmartStudy AI. "
            "I can help you organize your studies, "
            "prioritize difficult units and manage deadlines."
        )

    # STUDY PRIORITY

    if any(word in question for word in [
        "priority", "important", "study first",
        "which unit", "recommend"
    ]):

        unit = ranked_units[0]

        return (
            f"I recommend prioritizing {unit['name']}. "
            f"Its difficulty level is {unit['difficulty']}. "
            "You should allocate sufficient revision time to it."
        )

    # DIFFICULT UNITS

    if any(word in question for word in [
        "difficult", "hard", "weak"
    ]):

        difficult_units = [
            unit["name"]
            for unit in units
            if unit["difficulty"] == "Hard"
        ]

        if difficult_units:

            return (
                "These are your difficult units: "
                + ", ".join(difficult_units)
                + ". Give them additional study time "
                "and practice questions."
            )

        return (
            "You have not marked any units as difficult. "
            "Keep reviewing all your units regularly."
        )

    # EXAMINATION PREPARATION

    if any(word in question for word in [
        "exam", "examination", "revision"
    ]):

        upcoming = [
            unit for unit in units
            if unit["exam_date"] is not None
            and unit["exam_date"] >= date.today()
        ]

        if upcoming:

            result = "Your upcoming examinations:\n"

            for unit in upcoming:

                days = (
                    unit["exam_date"] - date.today()
                ).days

                result += (
                    f"\n• {unit['name']}: "
                    f"{days} days remaining."
                )

            return result

        return (
            "You have not entered any upcoming "
            "examination dates."
        )

    # ASSIGNMENT DEADLINES

    if any(word in question for word in [
        "assignment", "deadline", "task"
    ]):

        if tasks:

            urgent = sorted(
                tasks,
                key=lambda task: task["deadline"]
            )

            return (
                "Your assignments and deadlines:\n"
                + "\n".join(
                    f"• {task['name']} - {task['deadline']}"
                    for task in urgent
                )
            )

        return (
            "You have not entered any assignment "
            "deadlines yet."
        )

    # STUDY TIMETABLE

    if any(word in question for word in [
        "timetable", "schedule", "plan"
    ]):

        return (
            "Your study timetable is designed around "
            "unit difficulty and examination urgency. "
            "Open the Weekly Plan tab to view your "
            "generated schedule."
        )

    # MOTIVATION

    if any(word in question for word in [
        "motivate", "tired", "motivation"
    ]):

        return (
            "Remember that academic success comes from "
            "consistency. Break large topics into smaller "
            "tasks, take short breaks and celebrate your progress."
        )

    # DEFAULT RESPONSE

    return (
        "I can help you with study priorities, difficult units, "
        "examination preparation, assignments and your timetable. "
        "Please ask me about one of these areas."
    )


# ==========================================
# SIDEBAR: STUDENT INFORMATION
# ==========================================

st.sidebar.title("📚 SmartStudy AI")

st.sidebar.write("Your intelligent academic assistant.")

st.sidebar.divider()

st.sidebar.subheader("Student Profile")

student_name = st.sidebar.text_input(
    "Your name",
    value="Student"
)

daily_hours = st.sidebar.slider(
    "Available study hours per day",
    min_value=1,
    max_value=12,
    value=4
)

st.sidebar.subheader("University Units")

units_text = st.sidebar.text_area(
    "Enter your units",
    value="""Mathematics | Hard |
Database Systems | Medium |
Programming | Hard |""",
    height=130
)

st.sidebar.caption(
    "Format: Unit name | Difficulty | Exam date (YYYY-MM-DD). "
    "Exam date is optional."
)

st.sidebar.subheader("Assignments")

tasks_text = st.sidebar.text_area(
    "Enter assignments and deadlines",
    value="Marketing Assignment | 2026-12-15",
    height=90
)

st.sidebar.caption(
    "Format: Assignment name | Deadline (YYYY-MM-DD)"
)

generate_button = st.sidebar.button(
    "Generate My Study Plan",
    use_container_width=True
)

# ==========================================
# PROCESS STUDENT INFORMATION
# ==========================================

units = read_units(units_text)
tasks = read_tasks(tasks_text)

st.session_state.student = student_name

if generate_button:

    if not student_name.strip():

        st.sidebar.error("Please enter your name.")

    elif not units:

        st.sidebar.error(
            "Enter at least one valid unit. "
            "Use the format shown above."
        )

    else:

        st.session_state.plan = generate_plan(
            units,
            daily_hours
        )

        st.session_state.completed = set()

        st.sidebar.success(
            "Your personalized study plan is ready!"
        )


# ==========================================
# MAIN APPLICATION HEADER
# ==========================================

st.title("📚 SmartStudy AI")

st.write(
    f"Welcome, *{student_name}!* "
    "Your intelligent academic planning assistant."
)

st.caption(
    "Organize your studies, manage deadlines "
    "and improve your academic productivity."
)

st.divider()


# ==========================================
# DASHBOARD METRICS
# ==========================================

total_sessions = len(st.session_state.plan)

completed_sessions = len(
    st.session_state.completed
)

if total_sessions > 0:
    progress = completed_sessions / total_sessions
else:
    progress = 0

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("University Units", len(units))

with col2:
    st.metric("Daily Study Hours", daily_hours)

with col3:
    st.metric("Study Sessions", total_sessions)

with col4:
    st.metric("Completed Sessions", completed_sessions)

st.divider()


# ==========================================
# APPLICATION NAVIGATION
# ==========================================

dashboard_tab, plan_tab, deadline_tab, assistant_tab, progress_tab = st.tabs([
    "🏠 Dashboard",
    "📅 Weekly Plan",
    "📝 Deadlines",
    "🤖 AI Assistant",
    "📊 Progress"
])


# ==========================================
# DASHBOARD
# ==========================================

with dashboard_tab:

    st.subheader("Your Academic Dashboard")

    st.write(
        "SmartStudy AI analyses your academic information "
        "to help organize your study activities."
    )

    if units:

        st.subheader("Your Units")

        unit_data = []

        for unit in units:

            priority = calculate_priority(
                unit["difficulty"],
                unit["exam_date"]
            )

            if priority >= 7:
                level = "High"
            elif priority >= 4:
                level = "Medium"
            else:
                level = "Normal"

            unit_data.append({
                "Unit": unit["name"],
                "Difficulty": unit["difficulty"],
                "Priority": level,
                "Examination": (
                    str(unit["exam_date"])
                    if unit["exam_date"]
                    else "Not entered"
                )
            })

        st.dataframe(
            pd.DataFrame(unit_data),
            use_container_width=True,
            hide_index=True
        )

        ranked = sorted(
            units,
            key=lambda unit: calculate_priority(
                unit["difficulty"],
                unit["exam_date"]
            ),
            reverse=True
        )

        st.info(
            f"Recommended priority: *{ranked[0]['name']}*. "
            "Give this unit particular attention."
        )

    else:

        st.warning(
            "Enter your units in the sidebar "
            "and generate your study plan."
        )

    st.subheader("Getting Started")

    st.write("1. Enter your academic units.")
    st.write("2. Select your daily study hours.")
    st.write("3. Enter your assignment deadlines.")
    st.write("4. Click Generate My Study Plan.")
    st.write("5. Review your timetable and track your progress.")


# ==========================================
# WEEKLY STUDY PLAN
# ==========================================

with plan_tab:

    st.subheader("Your Personalized Weekly Timetable")

    if st.session_state.plan:

        plan_df = pd.DataFrame(st.session_state.plan)

        st.dataframe(
            plan_df.drop(columns=["Priority"]),
            use_container_width=True,
            hide_index=True
        )

        csv_data = plan_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "⬇️ Download Study Timetable",
            data=csv_data,
            file_name="SmartStudy_Weekly_Plan.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Your timetable has not been generated. "
            "Enter your information and click Generate My Study Plan."
        )


# ==========================================
# ASSIGNMENT DEADLINES
# ==========================================

with deadline_tab:

    st.subheader("Assignment and Examination Deadlines")

    if tasks:

        for task in sorted(
            tasks,
            key=lambda x: x["deadline"]
        ):

            days_left = (
                task["deadline"] - date.today()
            ).days

            if days_left < 0:

                st.error(
                    f"⚠️ {task['name']} - Deadline passed."
                )

            elif days_left <= 3:

                st.warning(
                    f"🔴 {task['name']} - "
                    f"{days_left} days remaining."
                )

            else:

                st.success(
                    f"📌 {task['name']} - "
                    f"Deadline: {task['deadline']}"
                )

    else:

        st.info(
            "No assignments entered. "
            "Add your assignments in the sidebar."
        )

    st.subheader("Examination Schedule")

    upcoming_exams = [
        unit for unit in units
        if unit["exam_date"] is not None
    ]

    if upcoming_exams:

        for unit in upcoming_exams:

            days_left = (
                unit["exam_date"] - date.today()
            ).days

            st.write(
                f"*{unit['name']}* — {unit['exam_date']} "
                f"({days_left} days remaining)"
            )

    else:

        st.info("No examination dates have been entered.")


# ==========================================
# AI STUDY ASSISTANT
# ==========================================

with assistant_tab:

    st.subheader("🤖 SmartStudy AI Assistant")

    st.write(
        "Ask questions about your studies, examination preparation, "
        "difficult units and assignments."
    )

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.write(message["content"])

    question = st.chat_input(
        "Ask SmartStudy AI a question..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        answer = study_assistant(
            question,
            units,
            tasks
        )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

        st.rerun()

    if st.button("Clear Chat History"):

        st.session_state.chat_history = []

        st.rerun()


# ==========================================
# STUDY PROGRESS TRACKING
# ==========================================

with progress_tab:

    st.subheader("📊 Your Study Progress")

    st.write(
        "Mark each study session as completed "
        "when you finish it."
    )

    if st.session_state.plan:

        for index, session in enumerate(
            st.session_state.plan
        ):

            session_id = (
                f"{session['Date']}_{index}"
            )

            is_completed = st.checkbox(
                f"{session['Day']} - "
                f"{session['Unit']} - "
                f"{session['Duration']}",
                value=session_id in st.session_state.completed,
                key=f"progress_{session_id}"
            )

            if is_completed:

                st.session_state.completed.add(session_id)

            else:

                st.session_state.completed.discard(session_id)

        completed = len(st.session_state.completed)

        total = len(st.session_state.plan)

        progress = completed / total if total else 0

        st.divider()

        st.metric(
            "Overall Study Completion",
            f"{progress * 100:.1f}%"
        )

        st.progress(progress)

        st.write(
            f"You have completed {completed} "
            f"out of {total} study sessions."
        )

        if progress == 1:

            st.success(
                "Congratulations! You completed all "
                "your planned sessions!"
            )

    else:

        st.info(
            "Generate a study timetable first "
            "to start tracking your progress."
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "SmartStudy AI | Intelligent Academic Planning Assistant | "
    "Developed using Python and Streamlit"
)