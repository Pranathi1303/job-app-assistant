"""
Defines the four AI agents that make up the job application analysis crew.

Each agent has a single, narrow responsibility (this is a core CrewAI design
principle — narrow roles produce more reliable output than one agent trying
to do everything at once).

Pipeline:
  1. Requirements Extractor  -> structures the raw job description
  2. Gap Analyst             -> compares resume against requirements
  3. Summary Writer          -> drafts a tailored professional summary
  4. Fit Scorer              -> scores overall fit + suggests improvements
"""
from crewai import Agent, Task, Crew, Process, LLM
from app.config import settings


def get_llm():
    """
    Creates the Gemini LLM client shared by all agents.
    CrewAI routes calls through LiteLLM internally, which requires model
    names in "provider/model-name" format.
    """
    return LLM(
        model=f"gemini/{settings.gemini_model}",
        api_key=settings.google_api_key,
        temperature=0.3,
    )

def build_agents(llm):
    requirements_extractor = Agent(
        role="Job Requirements Analyst",
        goal="Extract and clearly structure the key requirements, skills, and qualifications from a job description.",
        backstory=(
            "You are an expert technical recruiter who has reviewed thousands of job "
            "descriptions. You're skilled at separating must-have requirements from "
            "nice-to-haves, and at identifying the real skills behind vague corporate language."
        ),
        llm=llm,
        verbose=True,
    )

    gap_analyst = Agent(
        role="Resume Gap Analyst",
        goal="Compare a candidate's resume against structured job requirements and identify what matches and what's missing.",
        backstory=(
            "You are a career coach who specializes in honest, constructive resume "
            "feedback. You identify genuine gaps without being discouraging, and you "
            "always point out transferable skills the candidate may be underselling."
        ),
        llm=llm,
        verbose=True,
    )

    summary_writer = Agent(
        role="Application Summary Writer",
        goal="Write a concise, tailored professional summary connecting the candidate's background to this specific role.",
        backstory=(
            "You are a professional resume writer who specializes in crafting summaries "
            "that sound authentic and specific, never generic or full of buzzwords."
        ),
        llm=llm,
        verbose=True,
    )

    fit_scorer = Agent(
        role="Application Fit Evaluator",
        goal="Provide an honest overall fit score (0-100) and concrete, actionable suggestions to improve the application.",
        backstory=(
            "You are a hiring manager with high standards but a constructive mindset. "
            "You give realistic scores, not inflated ones, and your suggestions are "
            "always specific and actionable, never vague advice like 'be more confident'."
        ),
        llm=llm,
        verbose=True,
    )

    return requirements_extractor, gap_analyst, summary_writer, fit_scorer


def build_tasks(agents, job_description: str, resume_text: str):
    requirements_extractor, gap_analyst, summary_writer, fit_scorer = agents

    extract_task = Task(
        description=(
            f"Analyze this job description and extract a structured list of:\n"
            f"1. Must-have technical skills\n2. Nice-to-have skills\n"
            f"3. Required experience level\n4. Key responsibilities\n\n"
            f"JOB DESCRIPTION:\n{job_description}"
        ),
        expected_output="A clearly structured breakdown of requirements under the four categories above.",
        agent=requirements_extractor,
    )

    gap_task = Task(
        description=(
            f"Using the extracted job requirements, compare them against this resume "
            f"and identify: (1) strong matches, (2) partial matches/transferable skills, "
            f"(3) genuine gaps.\n\nRESUME:\n{resume_text}"
        ),
        expected_output="A three-part gap analysis: strong matches, transferable skills, and genuine gaps.",
        agent=gap_analyst,
        context=[extract_task],
    )

    summary_task = Task(
        description=(
            "Using the gap analysis, write a 3-4 sentence tailored professional summary "
            "that the candidate could use in a cover letter or application, honestly "
            "highlighting their strongest relevant points for this specific role."
        ),
        expected_output="A 3-4 sentence tailored professional summary, ready to use.",
        agent=summary_writer,
        context=[gap_task],
    )

    score_task = Task(
        description=(
            "Based on the gap analysis, provide: (1) a numeric fit score from 0-100, "
            "(2) 3-5 specific, actionable suggestions to strengthen this application. "
            "Format the score clearly as 'FIT SCORE: X/100' on its own line first."
        ),
        expected_output="A fit score line followed by 3-5 specific actionable suggestions.",
        agent=fit_scorer,
        context=[gap_task],
    )

    return [extract_task, gap_task, summary_task, score_task]


def run_analysis(job_description: str, resume_text: str) -> dict:
    """
    Runs the full agent crew sequentially and returns structured results.
    This is a synchronous, potentially slow call (LLM calls take time) —
    it should be run in a background task, not directly in a request handler.
    """
    llm = get_llm()
    agents = build_agents(llm)
    tasks = build_tasks(agents, job_description, resume_text)

    crew = Crew(
        agents=list(agents),
        tasks=tasks,
        process=Process.sequential,  # each task's output feeds the next
        verbose=True,
    )

    crew.kickoff()

    # Each task object holds its own output after kickoff() completes
    extract_task, gap_task, summary_task, score_task = tasks

    score_output = str(score_task.output)
    fit_score = None
    try:
        # crude parse for "FIT SCORE: 72/100" style line
        for line in score_output.splitlines():
            if "FIT SCORE" in line.upper():
                digits = "".join(c for c in line if c.isdigit())
                if digits:
                    fit_score = int(digits[:3]) if len(digits) >= 2 else int(digits)
                break
    except Exception:
        fit_score = None

    return {
        "job_requirements": str(extract_task.output),
        "gap_analysis": str(gap_task.output),
        "tailored_summary": str(summary_task.output),
        "fit_score": fit_score,
        "improvement_suggestions": score_output,
    }
