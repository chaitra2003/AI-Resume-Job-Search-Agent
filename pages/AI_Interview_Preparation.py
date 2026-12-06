
import streamlit as st
import requests

st.set_page_config(
    page_title="AI Interview Preparation",
    page_icon="🎯"
)

st.title("🎯 AI Interview Preparation Assistant")

# Get shared resume
resume_text = st.session_state.get("resume_text", "")

if resume_text:
    st.success("Your previously uploaded resume is connected!")
else:
    st.warning("Please upload your resume on the main page first.")

job_role = st.text_input(
    "Job Role",
    placeholder="Example: Software Testing Engineer"
)

job_description = st.text_area(
    "Paste Job Description",
    height=180
)

interview_type = st.selectbox(
    "Interview Category",
    [
        "Technical Interview",
        "HR Interview",
        "Coding Interview",
        "Mixed Interview"
    ]
)

difficulty = st.selectbox(
    "Difficulty Level",
    ["Beginner", "Intermediate", "Advanced"]
)

number_of_questions = st.slider(
    "Number of Questions",
    5, 20, 10
)

if st.button("Generate Interview Questions"):

    if not resume_text:
        st.warning("Upload your resume on the main page first.")

    elif not job_role.strip() or not job_description.strip():
        st.warning("Please enter the job role and job description.")

    else:
        prompt = f"""
You are an expert interview coach.

CANDIDATE RESUME:
{resume_text}

JOB ROLE:
{job_role}

JOB DESCRIPTION:
{job_description}

INTERVIEW TYPE:
{interview_type}

DIFFICULTY:
{difficulty}

NUMBER OF QUESTIONS:
{number_of_questions}

Generate interview questions based on the candidate's
actual resume and the job description.

For each question provide:
1. Interview question
2. Simple explanation
3. Sample answer
4. Practical example where appropriate

Do not invent candidate experience or qualifications.
Keep answers beginner-friendly.
"""

        try:
            with st.spinner("Preparing your interview questions..."):

                response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": "qwen2.5:3b",
                        "prompt": prompt,
                        "stream": False
                    },
                    timeout=600
                )

                response.raise_for_status()

                result = response.json()["response"]

            st.success("Interview guide generated!")

            st.subheader("Your Interview Preparation Guide")
            st.markdown(result)

            st.download_button(
                "Download Interview Guide",
                data=result,
                file_name="interview_preparation.txt",
                mime="text/plain"
            )

        except Exception as e:
            st.error(f"Something went wrong: {e}")
