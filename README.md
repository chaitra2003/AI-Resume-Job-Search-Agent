<p align="center">
  <img src="assets/project-banner.png" width="100%">
</p>
# AI Resume & Job Search Agent

## Project Overview

AI Resume & Job Search Agent is an AI-powered application designed to help job seekers analyze their resumes, compare them with job descriptions, improve their resumes, prepare for interviews, and track job applications.

The application uses a locally running Large Language Model (LLM) through Ollama, providing AI-powered assistance without relying on paid AI APIs.

## Features

### 1. AI Resume & Job Analyzer
- Upload a resume in PDF format.
- Paste multiple job descriptions.
- Calculate estimated resume-job match percentages.
- Identify matching and missing skills.
- Receive job suitability recommendations.

### 2. Resume Improvement Assistant
- Analyze resume strengths and weaknesses.
- Identify missing skills and ATS keywords.
- Generate an improved professional summary.
- Suggest improvements to projects and experience descriptions.

### 3. AI Interview Preparation
- Generate interview questions based on the resume and job description.
- Prepare for technical, HR, coding and mixed interviews.
- Support different difficulty levels.

### 4. Job Application Tracker
- Add and manage job applications.
- Track application status.
- Store company, job role, application date and notes.

### 5. Application Dashboard
- View application statistics.
- Monitor interview, offer and rejection counts.
- Visualize job application progress.

## Application Screenshots

### 1. AI Resume & Job Analyzer
![Resume Analyzer](screenshots/resume-analyzer.png)

### 2. Resume Improvement Assistant
![Resume Improvement](screenshots/resume-improvement.png)

### 3. AI Interview Preparation
![Interview Preparation](screenshots/interview-preparation.png)

### 4. Job Application Tracker
![Application Tracker](screenshots/application-tracker.png)

### 5. Application Dashboard
![Application Dashboard](screenshots/application-dashboard.png)


## Technologies Used

- Python 3.12
- Streamlit
- Ollama
- Qwen2.5:3b
- Requests
- Pandas
- PyPDF
- python-docx

## Installation and Setup

### Prerequisites

- Windows 11
- Python 3.12
- Git
- Ollama

### Step 1: Clone the repository

```bash
git clone https://github.com/chaitra2003/AI-Resume-Job-Search-Agent.git
cd AI-Resume-Job-Search-Agent
```

### Step 2: Install dependencies

```bash
py -3.12 -m pip install -r requirements.txt
```

### Step 3: Download the AI model

Install Ollama and run:

```bash
ollama pull qwen2.5:3b
```

### Step 4: Start Ollama

Make sure Ollama is running on your computer.

### Step 5: Start the application

```bash
py -3.12 -m streamlit run app.py
```

Open the localhost URL displayed in the terminal.

## Project Structure

```text
AIA/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── applications_sample.csv
│
├── .streamlit/
│   └── config.toml
│
├── screenshots/
│
└── pages/
    ├── Job_Application_Tracker.py
    ├── Resume_Improvement_Assistant.py
    ├── AI_Interview_Preparation.py
    └── Application_Dashboard.py
```

Note: The personal applications.csv file is created and maintained locally and is excluded from GitHub.

## AI Model

The project uses Qwen2.5:3b through Ollama. The model runs locally on the user's computer.

## Application Workflow

1. Upload your resume.
2. Paste one or more job descriptions.
3. Analyze job matches and identify skill gaps.
4. Improve your resume using AI suggestions.
5. Generate interview questions for selected job roles.
6. Track applications and monitor progress.

Job applications are submitted manually by the user.

## System Architecture

The following diagram illustrates the overall architecture and workflow of the AI Resume & Job Search Agent.

<p align="center">
  <img src="assets/architecture-diagram.png" width="100%" alt="AI Resume and Job Search Agent Architecture">
</p>


## Future Enhancements

- Online deployment.
- More advanced resume analysis.
- Additional AI interview features.
- Job portal integrations.
- Improved application analytics.

## Disclaimer

AI-generated resume suggestions and job match percentages are estimates. Users should review AI-generated content before using it in job applications.
