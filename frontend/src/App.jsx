import { useState, useRef } from "react";
import "./App.css";
import ScoreDial from "./ScoreDial";
import { extractResumeText, createSession, pollSession } from "./api";

const AGENT_STEPS = [
  { key: "job_requirements", name: "Requirements Analyst", description: "Structuring the job description" },
  { key: "gap_analysis", name: "Gap Analyst", description: "Comparing resume against requirements" },
  { key: "tailored_summary", name: "Summary Writer", description: "Drafting a tailored summary" },
  { key: "improvement_suggestions", name: "Fit Evaluator", description: "Scoring fit and suggesting improvements" },
];

function App() {
  const [jobDescription, setJobDescription] = useState("");
  const [resumeText, setResumeText] = useState("");
  const [status, setStatus] = useState("idle"); // idle | running | completed | failed
  const [result, setResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState("");
  const [uploading, setUploading] = useState(false);
  const fileInputRef = useRef(null);

  // Roughly estimates which agent is "active" based on elapsed running time,
  // since the backend doesn't stream per-agent progress in this version.
  const [activeStep, setActiveStep] = useState(0);

  async function handleFileUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setErrorMsg("");
    try {
      const { text } = await extractResumeText(file);
      setResumeText(text);
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleSubmit() {
    if (!jobDescription.trim() || !resumeText.trim()) {
      setErrorMsg("Please provide both a job description and your resume content.");
      return;
    }
    setErrorMsg("");
    setStatus("running");
    setResult(null);
    setActiveStep(0);

    const stepTimer = setInterval(() => {
      setActiveStep((s) => Math.min(s + 1, AGENT_STEPS.length - 1));
    }, 6000);

    try {
      const session = await createSession(jobDescription, resumeText);
      const finalSession = await pollSession(session.id, () => {});
      clearInterval(stepTimer);

      if (finalSession.status === "completed") {
        setActiveStep(AGENT_STEPS.length - 1);
        setResult(finalSession.result);
        setStatus("completed");
      } else {
        setStatus("failed");
        setErrorMsg(finalSession.error || "Analysis failed. Please try again.");
      }
    } catch (err) {
      clearInterval(stepTimer);
      setStatus("failed");
      setErrorMsg(err.message);
    }
  }

  function handleCopy(text) {
    navigator.clipboard.writeText(text);
  }

  function handleReset() {
    setStatus("idle");
    setResult(null);
    setErrorMsg("");
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <span className="app-eyebrow">Multi-Agent Career Tool</span>
          <h1 className="app-title">Application Fit Analyst</h1>
        </div>
      </header>
      <p className="app-tagline">
        Four AI agents read a job description and a resume the way a recruiter, a career
        coach, and a hiring manager would — together. Paste both below to get a structured
        gap analysis, a tailored summary, and an honest fit score.
      </p>

      {status === "idle" || status === "failed" ? (
        <>
          {errorMsg && <div className="error-banner">{errorMsg}</div>}
          <div className="divider-row">
            <div className="panel">
              <div className="field-label">
                Job Description
                <span className="field-hint">Paste the full posting</span>
              </div>
              <textarea
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the job description here..."
              />
            </div>

            <div className="panel">
              <div className="field-label">
                Your Resume
                <span className="field-hint">Paste text or upload a PDF</span>
              </div>
              <textarea
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                placeholder="Paste your resume text here..."
              />
              <div className="upload-row">
                <button
                  className="upload-btn"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={uploading}
                >
                  {uploading ? "Reading PDF..." : "Upload PDF instead"}
                </button>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="application/pdf"
                  style={{ display: "none" }}
                  onChange={handleFileUpload}
                />
              </div>
            </div>
          </div>

          <div className="submit-row">
            <button className="btn-primary" onClick={handleSubmit}>
              Run Analysis
            </button>
          </div>
        </>
      ) : null}

      {status === "running" && (
        <div className="panel">
          <div className="field-label">Agents at work</div>
          <div className="agent-list">
            {AGENT_STEPS.map((step, i) => (
              <div className="agent-row" key={step.key}>
                <div className={`agent-dot ${i < activeStep ? "done" : i === activeStep ? "active" : ""}`} />
                <div className="agent-name">{step.name}</div>
                <div className="agent-status">
                  {i < activeStep ? "Done" : i === activeStep ? "Working" : "Queued"}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {status === "completed" && result && (
        <div>
          <div className="results-header">
            <ScoreDial score={result.fit_score} />
            <div className="results-summary">
              <h2>Analysis complete</h2>
              <p>Here's how this resume stacks up against the role, and what to do next.</p>
            </div>
          </div>

          <div className="section-block">
            <h3><span className="tag tag-accent">Step 1</span> Structured Job Requirements</h3>
            <div className="content-card">{result.job_requirements}</div>
          </div>

          <div className="section-block">
            <h3><span className="tag tag-match">Step 2</span> Gap Analysis</h3>
            <div className="content-card">{result.gap_analysis}</div>
          </div>

          <div className="section-block">
            <h3>
              <span className="tag tag-accent">Step 3</span> Tailored Summary
              <button className="copy-btn" onClick={() => handleCopy(result.tailored_summary)}>Copy</button>
            </h3>
            <div className="content-card">{result.tailored_summary}</div>
          </div>

          <div className="section-block">
            <h3><span className="tag tag-gap">Step 4</span> Suggestions to Improve Fit</h3>
            <div className="content-card">{result.improvement_suggestions}</div>
          </div>

          <div className="submit-row">
            <button className="btn-primary" onClick={handleReset}>Run another analysis</button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
