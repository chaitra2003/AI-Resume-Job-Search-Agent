
import streamlit as st
import requests
import json
import re
from pypdf import PdfReader

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Resume & Job Search Agent",
    page_icon="🤖",
    layout="wide"
)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "resume_text" not in st.session_state:
    st.session_state["resume_text"] = ""

if "analysis_results" not in st.session_state:
    st.session_state["analysis_results"] = []

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def extract_json_object(raw_text):
    """Extract and validate a JSON object from AI output."""

    if not isinstance(raw_text, str) or not raw_text.strip():
        raise ValueError("The AI returned an empty response.")

    cleaned = raw_text.strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned,
            flags=re.IGNORECASE
        )
        cleaned = re.sub(r"\s*```$", "", cleaned)

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise ValueError(
            "The AI response did not contain valid JSON."
        )

    result = json.loads(cleaned[start:end + 1])

    if not isinstance(result, dict):
        raise ValueError("The AI response format is incorrect.")

    return result


def as_list(value):
    """Convert AI output into a clean list."""

    if isinstance(value, list):
        return [
            str(item).strip()
            for item in value
            if item is not None and str(item).strip()
        ]

    if isinstance(value, str) and value.strip():
        return [value.strip()]

    return []


def safe_text(value, fallback="Not specified"):
    """Safely convert a value into text."""

    if value is None:
        return fallback

    value = str(value).strip()

    return value if value else fallback


def filter_supported_skills(skills, resume_text):
    """
    Keep only skills whose wording is explicitly supported
    by the resume text.
    """

    resume_lower = resume_text.lower()
    supported = []

    for skill in skills:
        skill = str(skill).strip()

        if skill and skill.lower() in resume_lower:
            if skill.lower() not in [
                existing.lower() for existing in supported
            ]:
                supported.append(skill)

    return supported


# --------------------------------------------------
# AI JOB ANALYSIS FUNCTION
# --------------------------------------------------

def analyze_one_job(resume_text, job_description, job_number):

    prompt = f"""
You are an accurate resume-to-job-description matching assistant.

Compare the candidate resume with ONLY the one job description below.

IMPORTANT RULES:

- Match percentage must be between 0 and 100.
- Only include skills actually supported by the resume
  in matching_skills.
- Include relevant missing requirements in missing_skills.
- Do not invent candidate experience.
- Do not invent qualifications or certifications.
- Do not assume experience that is not stated.
- Keep explanations clear and concise.
- Return JSON only.

Use the exact job title stated in the job description.
If no title is clearly stated, use:
"Job {job_number} - Title Not Specified".

Return this JSON structure:

{{
    "job_number": {job_number},
    "job_title": "Job title",
    "match_percentage": 50,
    "matching_skills": [],
    "missing_skills": [],
    "experience_match": "Brief explanation",
    "education_match": "Brief explanation",
    "suitability": "Brief explanation",
    "improvement_suggestions": []
}}

RESUME:
{resume_text[:9000]}

JOB DESCRIPTION:
{job_description[:4500]}
"""

    # Send request to Ollama

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0.1,
                    "num_predict": 1200
                }
            },
            timeout=600
        )

        response.raise_for_status()

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot connect to Ollama. Please make sure "
            "Ollama is installed and running."
        )

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "The AI request timed out. Please try again."
        )

    except requests.exceptions.HTTPError as error:
        raise RuntimeError(
            f"Ollama returned an HTTP error: {error}"
        )

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Unable to complete AI analysis: {error}"
        )

    # Read Ollama response

    try:
        response_data = response.json()
    except ValueError:
        raise ValueError(
            "Ollama returned an invalid response."
        )

    if not isinstance(response_data, dict):
        raise ValueError("Unexpected Ollama response format.")

    raw_result = response_data.get("response", "")

    if not isinstance(raw_result, str) or not raw_result.strip():
        raise ValueError(
            f"The AI returned an empty response for Job {job_number}."
        )

    # Extract JSON

    try:
        result = extract_json_object(raw_result)

    except (ValueError, json.JSONDecodeError) as error:
        raise ValueError(
            f"Could not read the AI result for Job {job_number}: {error}"
        )

    # Validate job title

    title = safe_text(
        result.get("job_title"),
        f"Job {job_number} - Title Not Specified"
    )

    if title.lower() in ("none", "null", "untitled job", ""):
        title = f"Job {job_number} - Title Not Specified"

    # Validate match percentage

    try:
        percentage = int(
            float(result.get("match_percentage", 0))
        )
    except (TypeError, ValueError, OverflowError):
        percentage = 0

    percentage = max(0, min(100, percentage))

    # Validate matching skills against resume text

    matching_skills = filter_supported_skills(
        as_list(result.get("matching_skills")),
        resume_text
    )

    missing_skills = as_list(
        result.get("missing_skills")
    )

    suggestions = as_list(
        result.get("improvement_suggestions")
    )

    return {
        "job_number": job_number,
        "job_title": title,
        "match_percentage": percentage,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "experience_match": safe_text(
            result.get("experience_match")
        ),
        "education_match": safe_text(
            result.get("education_match")
        ),
        "suitability": safe_text(
            result.get("suitability")
        ),
        "improvement_suggestions": suggestions
    }


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    padding: 28px;
    border-radius: 15px;
    background: linear-gradient(120deg, #312E81, #581C87);
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 34px;
}

.hero p {
    color: #E0E7FF;
    font-size: 16px;
}

.section-title {
    font-size: 23px;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 10px;
}

div.stButton > button {
    background-color: #8B5CF6;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}

div.stButton > button:hover {
    background-color: #7C3AED;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# WELCOME SECTION
# --------------------------------------------------

st.markdown("""
<div class="hero">

    <h1>🤖 AI Resume & Job Search Agent</h1>

    <p>
        Analyze your resume, discover suitable jobs and identify
        the skills you need to improve — all in one place.
    </p>

</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# STEP 1: RESUME UPLOAD
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📄 1. Upload Your Resume</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    resume = st.file_uploader(
        "Upload your resume in PDF format",
        type=["pdf"]
    )

    if resume is not None:

        try:
            reader = PdfReader(resume)

            extracted_text = ""

            for page in reader.pages:
                extracted_text += (
                    page.extract_text() or ""
                ) + "\n"

            if extracted_text.strip():

                st.session_state["resume_text"] = extracted_text

                st.success(
                    "Resume uploaded and processed successfully!"
                )

            else:

                st.warning(
                    "No readable text found. "
                    "Please upload a text-based PDF."
                )

        except Exception as error:

            st.error(
                f"Could not read the PDF: {error}"
            )

    if st.session_state["resume_text"]:

        st.info(
            "Your resume is available for AI analysis."
        )


# --------------------------------------------------
# STEP 2: JOB DESCRIPTION INPUT
# --------------------------------------------------

st.markdown(
    '<div class="section-title">💼 2. Enter Job Descriptions</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    number_of_jobs = st.number_input(
        "How many jobs do you want to compare?",
        min_value=1,
        max_value=5,
        value=2,
        step=1
    )

    job_descriptions = []

    for i in range(int(number_of_jobs)):

        st.markdown(f"**Job {i + 1}**")

        job = st.text_area(
            f"Paste Job Description {i + 1}",
            height=140,
            key=f"job_{i}",
            placeholder="Paste the complete job description here..."
        )

        job_descriptions.append(job)


# --------------------------------------------------
# STEP 3: JOB COMPARISON
# --------------------------------------------------

st.markdown(
    '<div class="section-title">🎯 3. Find Your Best Job Matches</div>',
    unsafe_allow_html=True
)

if st.button(
    "🚀 Recommend Best Jobs",
    use_container_width=True
):

    resume_text = st.session_state["resume_text"]

    if not resume_text.strip():

        st.warning(
            "Please upload your resume first."
        )

    elif not any(
        job.strip() for job in job_descriptions
    ):

        st.warning(
            "Please enter at least one job description."
        )

    elif any(
        not job.strip() for job in job_descriptions
    ):

        st.warning(
            "Please fill in all job description boxes."
        )

    else:

        jobs = []

        progress = st.progress(0)

        status = st.empty()

        try:

            for index, job_description in enumerate(
                job_descriptions
            ):

                job_number = index + 1

                status.info(
                    f"🤖 Analyzing Job {job_number} of "
                    f"{len(job_descriptions)}..."
                )

                job_result = analyze_one_job(
                    resume_text,
                    job_description,
                    job_number
                )

                jobs.append(job_result)

                progress.progress(
                    (index + 1) / len(job_descriptions)
                )

            status.empty()

            progress.empty()

            # Sort jobs by match percentage

            jobs.sort(
                key=lambda item: item["match_percentage"],
                reverse=True
            )

            st.session_state["analysis_results"] = jobs

            # --------------------------------------------------
            # RESULTS DASHBOARD
            # --------------------------------------------------

            st.markdown("---")

            st.header(
                "🏆 Your Job Recommendation Dashboard"
            )

            st.caption(
                "Jobs are ranked according to their estimated "
                "resume match. Each job was analyzed separately."
            )

            for index, job in enumerate(jobs):

                title = job["job_title"]

                percentage = job["match_percentage"]

                with st.container(border=True):

                    col1, col2 = st.columns([3, 1])

                    with col1:

                        st.subheader(title)

                        st.caption(
                            f"Original input: Job {job['job_number']}"
                        )

                        if index == 0:

                            st.success(
                                "⭐ Best Matching Job"
                            )

                    with col2:

                        st.metric(
                            "Match Score",
                            f"{percentage}%"
                        )

                    st.progress(percentage)

                    st.markdown(
                        "**✅ Matching Skills**"
                    )

                    matching_skills = job["matching_skills"]

                    st.write(
                        ", ".join(matching_skills)
                        if matching_skills
                        else "No explicitly supported matching skills identified."
                    )

                    st.markdown(
                        "**📌 Missing Skills**"
                    )

                    missing_skills = job["missing_skills"]

                    st.write(
                        ", ".join(missing_skills)
                        if missing_skills
                        else "No missing skills identified by the AI."
                    )

                    with st.expander(
                        "View Detailed Analysis"
                    ):

                        st.markdown(
                            "**Experience Match**"
                        )

                        st.write(
                            job["experience_match"]
                        )

                        st.markdown(
                            "**Education Match**"
                        )

                        st.write(
                            job["education_match"]
                        )

                        st.markdown(
                            "**Why This Job Is Suitable**"
                        )

                        st.write(
                            job["suitability"]
                        )

                        st.markdown(
                            "**Improvement Suggestions**"
                        )

                        if job["improvement_suggestions"]:

                            for suggestion in job[
                                "improvement_suggestions"
                            ]:

                                st.write("• " + suggestion)

                        else:

                            st.write(
                                "No suggestions returned."
                            )

            # --------------------------------------------------
            # FINAL RECOMMENDATIONS
            # --------------------------------------------------

            st.markdown("---")

            st.subheader(
                "🎯 Final Recommendations"
            )

            st.success(
                f"🏆 Best Match: {jobs[0]['job_title']} "
                f"({jobs[0]['match_percentage']}%)"
            )

            if len(jobs) > 1:

                st.info(
                    f"🥈 Second Best Match: "
                    f"{jobs[1]['job_title']} "
                    f"({jobs[1]['match_percentage']}%)"
                )

            else:

                st.info(
                    "🥈 Second Best Match: Not available"
                )

            # --------------------------------------------------
            # SKILLS TO LEARN
            # --------------------------------------------------

            skills_to_learn = []

            for job in jobs:

                for skill in job["missing_skills"]:

                    if skill.lower() not in [
                        existing.lower()
                        for existing in skills_to_learn
                    ]:

                        skills_to_learn.append(skill)

            st.subheader(
                "📚 Skills You Should Consider Learning"
            )

            if skills_to_learn:

                for skill in skills_to_learn:

                    st.write("• " + skill)

            else:

                st.write(
                    "The AI did not identify specific missing skills."
                )

            st.caption(
                "Note: Match percentages and recommendations are "
                "AI-generated estimates, not guaranteed measures "
                "of job suitability. Review the job requirements "
                "before applying."
            )

            st.success(
                "Job comparison completed!"
            )

        # --------------------------------------------------
        # ERROR HANDLING
        # --------------------------------------------------

        except RuntimeError as error:

            status.empty()

            progress.empty()

            st.error(str(error))

        except requests.exceptions.ConnectionError:

            status.empty()

            progress.empty()

            st.error(
                "Cannot connect to Ollama. Please make sure "
                "Ollama is installed and running."
            )

        except requests.exceptions.Timeout:

            status.empty()

            progress.empty()

            st.error(
                "The AI request timed out. Please try again."
            )

        except requests.exceptions.HTTPError as error:

            status.empty()

            progress.empty()

            st.error(
                f"Ollama returned an HTTP error: {error}"
            )

        except (ValueError, json.JSONDecodeError) as error:

            status.empty()

            progress.empty()

            st.error(
                f"Could not process the AI response: {error}"
            )

        except Exception as error:

            status.empty()

            progress.empty()

            st.error(
                f"Something went wrong: {error}"
            )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.caption(
    "AI Resume & Job Search Agent | "
    "Powered by Streamlit and Ollama"
)
