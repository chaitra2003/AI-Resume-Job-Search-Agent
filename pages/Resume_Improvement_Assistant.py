
import streamlit as st
import requests

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI Resume Improvement Assistant",
    page_icon="📄",
    layout="wide"
)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"

# ==================================================
# CUSTOM STYLING
# ==================================================

st.markdown("""
<style>
.resume-hero {
    padding: 25px;
    border-radius: 15px;
    background: linear-gradient(120deg, #312E81, #581C87);
    margin-bottom: 25px;
}
.resume-hero h1 {
    color: white;
}
.resume-hero p {
    color: #E0E7FF;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# HELPER FUNCTION
# ==================================================

def generate_improvement_report(resume_text, job_description):

    prompt = f"""
You are an expert professional resume optimization assistant.

Analyze the candidate's resume against the target job description.

CANDIDATE RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_description[:5000]}

Provide a detailed report with these sections:

1. RESUME STRENGTHS
Identify the candidate's existing strengths.

2. MISSING SKILLS
Identify skills required by the job but not found in the resume.

3. ATS KEYWORDS
List important job-related keywords that are genuinely
supported by the candidate's experience.
Separate existing keywords from suggested keywords.

4. IMPROVED PROFESSIONAL SUMMARY
Rewrite the candidate's summary using professional language.
Do not add qualifications or experience that are not provided.

5. PROJECT IMPROVEMENTS
Suggest ways to describe existing projects more effectively.
Do not invent project outcomes or technologies.

6. EXPERIENCE IMPROVEMENTS
Rewrite existing experience bullet points using clear,
action-oriented professional language.
Do not invent responsibilities or achievements.

7. SKILLS TO LEARN
Suggest relevant skills that the candidate can develop.

8. FINAL RECOMMENDATIONS
Provide practical steps to improve the resume for this job.

IMPORTANT:
- Never invent candidate qualifications.
- Separate existing skills from missing skills.
- Do not claim the resume is ATS-certified.
- Use simple, professional language.
- Keep suggestions relevant to the supplied job description.
- Clearly label suggested improvements that require verification.
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            },
            timeout=600
        )

        response.raise_for_status()

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot connect to Ollama. Please start Ollama "
            "and make sure the qwen2.5:3b model is available."
        )

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "The AI request took too long. Please try again."
        )

    except requests.exceptions.HTTPError as e:
        raise RuntimeError(
            f"Ollama returned an HTTP error: {e}"
        )

    except requests.exceptions.RequestException as e:
        raise RuntimeError(
            f"Unable to complete the AI request: {e}"
        )

    try:
        data = response.json()
    except ValueError:
        raise RuntimeError(
            "Ollama returned an invalid response. Please try again."
        )

    if not isinstance(data, dict):
        raise RuntimeError("The AI returned an unexpected response.")

    result = data.get("response", "")

    if not isinstance(result, str) or not result.strip():
        raise RuntimeError(
            "The AI returned an empty report. Please try again."
        )

    return result.strip()


# ==================================================
# WELCOME SECTION
# ==================================================

st.markdown("""
<div class="resume-hero">
    <h1>📄 AI Resume Improvement Assistant</h1>
    <p>
        Optimize your resume, improve ATS compatibility and
        get personalized career improvement suggestions.
    </p>
</div>
""", unsafe_allow_html=True)

# ==================================================
# SHARED RESUME
# ==================================================

resume_text = st.session_state.get("resume_text", "")

st.subheader("1. Your Resume")

if resume_text and isinstance(resume_text, str):
    st.success("Your previously uploaded resume is connected!")
    st.caption("Your resume text is ready for AI analysis.")
else:
    st.warning(
        "Please upload your resume on the main page first."
    )

st.markdown("---")

# ==================================================
# JOB DESCRIPTION
# ==================================================

st.subheader("2. Target Job Description")

job_description = st.text_area(
    "Paste the job description here",
    height=200,
    placeholder="Paste the complete job description...",
    key="improvement_job_description"
)

# ==================================================
# ANALYSIS BUTTON
# ==================================================

if st.button(
    "✨ Improve My Resume",
    use_container_width=True
):

    if not resume_text or not isinstance(resume_text, str) or not resume_text.strip():

        st.warning(
            "Please upload your resume on the main page first."
        )

    elif not job_description or not job_description.strip():

        st.warning(
            "Please enter a job description before starting the analysis."
        )

    else:

        try:

            with st.spinner(
                "🤖 AI is analyzing and improving your resume..."
            ):

                result = generate_improvement_report(
                    resume_text,
                    job_description
                )

            # Save report in session state
            st.session_state["resume_improvement_report"] = result

            st.success("Resume analysis completed!")

        except RuntimeError as e:

            st.error(str(e))

        except Exception as e:

            st.error(
                "An unexpected error occurred while improving your resume."
            )

            st.caption(f"Technical details: {e}")


# ==================================================
# DISPLAY REPORT
# ==================================================

result = st.session_state.get(
    "resume_improvement_report",
    ""
)

if result:

    st.markdown("---")

    st.header("📊 Your Resume Improvement Report")

    st.markdown(result)

    st.download_button(
        label="📥 Download Improvement Report",
        data=result,
        file_name="resume_improvement_report.txt",
        mime="text/plain",
        use_container_width=True
    )


# ==================================================
# FOOTER
# ==================================================

st.markdown("---")

st.caption(
    "AI Resume Improvement Assistant | Powered by Ollama"
)
