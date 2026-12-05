import streamlit as st
import datetime

# APPLICATION CONFIGURATION
st.set_page_config(
    page_title="Smart Student Study Planner",
    page_icon="📚",
    layout="centered"
)

# PRESERVE GENERATED TIMETABLE
if "timetable" not in st.session_state:
    st.session_state.timetable = None

if "plan_student" not in st.session_state:
    st.session_state.plan_student = ""

# APPLICATION TITLE
st.title("📚 Smart Student Study Planner")

st.write(
    "Your personal study assistant. "
    "Organize your subjects, manage your time "
    "and monitor your academic progress."
)

st.divider()

# 1. STUDENT INFORMATION
st.header("1. Student Information")

student_name = st.text_input("Enter your name")

# 2. STUDY DETAILS
st.header("2. Study Details")

subjects = st.text_area(
    "Enter your subjects separated by commas",
    placeholder="Mathematics, Artificial Intelligence, Database Systems"
)

study_hours = st.number_input(
    "How many hours can you study daily?",
    min_value=1,
    max_value=12,
    value=4
)

difficult_subjects = st.text_input(
    "Which subjects do you find difficult?",
    placeholder="Mathematics, Database Systems"
)

start_time = st.time_input(
    "What time would you like to start studying?",
    value=datetime.time(8, 0)
)

# 3. GENERATE STUDY PLAN
if st.button("Generate My Study Plan"):

    if not student_name.strip() or not subjects.strip():

        st.warning("Please enter your name and subjects.")
        st.session_state.timetable = None

    else:

        subject_list = list(dict.fromkeys([
            subject.strip()
            for subject in subjects.split(",")
            if subject.strip()
        ]))

        difficult_list = [
            subject.strip().lower()
            for subject in difficult_subjects.split(",")
            if subject.strip()
        ]

        # INTELLIGENT DECISION MAKING
        priorities = []

        for subject in subject_list:

            if subject.lower() in difficult_list:
                priority = 2
            else:
                priority = 1

            priorities.append((subject, priority))

        number_of_subjects = len(priorities)

        break_minutes = 15
        total_minutes = int(study_hours * 60)

        total_break_time = (
            break_minutes * (number_of_subjects - 1)
        )

        available_minutes = (
            total_minutes - total_break_time
        )

        if available_minutes < number_of_subjects:

            st.error(
                "Not enough study time for all subjects. "
                "Increase your daily study hours or reduce "
                "the number of subjects."
            )

            st.session_state.timetable = None

        else:

            total_priority = sum(
                priority for subject, priority in priorities
            )

            allocations = []

            for subject, priority in priorities:

                minutes = (
                    available_minutes * priority / total_priority
                )

                allocations.append(int(minutes))

            difference = (
                available_minutes - sum(allocations)
            )

            allocations[0] += difference

            # GENERATE TIMETABLE
            current_time = (
                start_time.hour * 60 + start_time.minute
            )

            timetable = []

            for index, (subject, priority) in enumerate(priorities):

                duration = allocations[index]

                start_hour = (current_time // 60) % 24
                start_minute = current_time % 60

                current_time += duration

                end_hour = (current_time // 60) % 24
                end_minute = current_time % 60

                start = f"{start_hour:02d}:{start_minute:02d}"
                end = f"{end_hour:02d}:{end_minute:02d}"

                timetable.append({
                    "Time": f"{start} - {end}",
                    "Activity": subject,
                    "Duration": f"{duration} minutes"
                })

                if index < number_of_subjects - 1:

                    break_start = current_time
                    current_time += break_minutes
                    break_end = current_time

                    timetable.append({
                        "Time": (
                            f"{(break_start // 60) % 24:02d}:"
                            f"{break_start % 60:02d} - "
                            f"{(break_end // 60) % 24:02d}:"
                            f"{break_end % 60:02d}"
                        ),
                        "Activity": "Short Break",
                        "Duration": "15 minutes"
                    })

            # SAVE TIMETABLE IN SESSION STATE
            st.session_state.timetable = timetable
            st.session_state.plan_student = student_name

# DISPLAY GENERATED TIMETABLE
if st.session_state.timetable is not None:

    st.success(
        f"Welcome, {st.session_state.plan_student}!"
    )

    st.header("3. Your Personalized Study Timetable")

    st.table(st.session_state.timetable)

    # 4. DOWNLOAD STUDY PLAN
    st.header("4. Download Study Plan 📥")

    st.write(
        "Download and save your personalized study timetable "
        "for future reference and revision."
    )

    download_content = (
        "SMART STUDENT STUDY PLANNER\n"
        "MY PERSONALIZED STUDY TIMETABLE\n"
        "================================\n\n"
        f"Student: {st.session_state.plan_student}\n"
        f"Date: {datetime.date.today()}\n\n"
        "TIME | ACTIVITY | DURATION\n"
        "--------------------------------\n"
    )

    for item in st.session_state.timetable:

        download_content += (
            f"{item['Time']} | "
            f"{item['Activity']} | "
            f"{item['Duration']}\n"
        )

    st.download_button(
        label="📥 Download My Study Plan",
        data=download_content,
        file_name="My_Study_Plan.txt",
        mime="text/plain",
        key="download_study_plan"
    )

    # 5. SUBJECT PRIORITY ANALYSIS
    st.header("5. Subject Priority Analysis")

    for item in st.session_state.timetable:

        if item["Activity"] == "Short Break":
            continue

        subject = item["Activity"]

        if subject.lower() in [
            s.strip().lower()
            for s in difficult_subjects.split(",")
        ]:

            st.write(f"🔴 {subject} - High Priority")

        else:

            st.write(f"🟢 {subject} - Normal Priority")

    # 6. STUDY RECOMMENDATIONS
    st.header("6. Study Recommendations")

    st.info(
        "Your difficult subjects receive more study "
        "time because they have been assigned higher priority."
    )

    st.write("• Take short breaks between study sessions.")
    st.write("• Review your notes regularly.")
    st.write("• Practice questions in difficult subjects.")

    st.success(
        "Your personalized study plan "
        "has been generated successfully!"
    )

# 7. AI STUDY ASSISTANT
st.divider()

st.header("7. AI Study Assistant 🤖")

st.write(
    "Ask questions about studying, examinations "
    "and time management."
)

question = st.text_input(
    "What would you like help with?",
    placeholder="How can I prepare for Mathematics?"
)

if st.button("Ask Study Assistant"):

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        user_question = question.lower()

        if "mathematics" in user_question or "math" in user_question:

            response = (
                "Practice Mathematics questions daily. "
                "Understand formulas, review your mistakes "
                "and start with easier questions before "
                "attempting difficult ones."
            )

        elif "exam" in user_question:

            response = (
                "Prepare early, create a revision timetable, "
                "review your notes and practice past examination papers."
            )

        elif "time" in user_question or "manage" in user_question:

            response = (
                "Use a daily timetable, prioritize difficult "
                "subjects, avoid distractions and take short breaks."
            )

        elif "memory" in user_question or "remember" in user_question:

            response = (
                "Use active recall, regular revision and practice "
                "questions to improve your memory."
            )

        elif "stress" in user_question or "tired" in user_question:

            response = (
                "Take a short break, organize your workload "
                "and maintain a healthy study routine."
            )

        else:

            response = (
                "Break your study problem into smaller tasks. "
                "Review your notes and practice questions. "
                "You can ask me about Mathematics, examinations, "
                "time management, memory or stress."
            )

        st.success("Study Assistant Response")
        st.write(response)

# 8. STUDY PROGRESS TRACKER
st.divider()

st.header("8. Study Progress Tracker 📊")

st.write(
    "Monitor the subjects you have completed."
)

progress_subjects = st.text_input(
    "Enter subjects to track, separated by commas",
    placeholder="Mathematics, AI, Database Systems"
)

if progress_subjects.strip():

    progress_list = list(dict.fromkeys([
        subject.strip()
        for subject in progress_subjects.split(",")
        if subject.strip()
    ]))

    st.subheader("Your Study Checklist")

    completed_count = 0

    for subject in progress_list:

        completed = st.checkbox(
            f"Completed: {subject}",
            key=f"progress_{subject}"
        )

        if completed:
            completed_count += 1

    total_subjects = len(progress_list)

    progress_percentage = (
        completed_count / total_subjects
    )

    st.subheader("Your Learning Progress")

    st.progress(progress_percentage)

    st.write(
        f"Completed {completed_count} out of "
        f"{total_subjects} subjects."
    )

    st.write(
        f"Overall progress: {progress_percentage * 100:.0f}%"
    )

    if completed_count == total_subjects:

        st.success(
            "Congratulations! You have completed all your subjects!"
        )

    elif completed_count > 0:

        st.info("Good progress! Keep working towards your goals.")

    else:

        st.warning("Start your first study session today!")