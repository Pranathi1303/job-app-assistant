// Centralized API calls to the FastAPI backend.
// Change API_BASE if your backend runs on a different port or is deployed.
const API_BASE = "http://localhost:8000";

export async function extractResumeText(file) {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_BASE}/api/resume/extract-text`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to extract resume text.");
  }
  return res.json(); // { text: "..." }
}

export async function createSession(jobDescription, resumeText) {
  const res = await fetch(`${API_BASE}/api/sessions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ job_description: jobDescription, resume_text: resumeText }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Failed to start analysis.");
  }
  return res.json(); // Session object
}

export async function getSession(sessionId) {
  const res = await fetch(`${API_BASE}/api/sessions/${sessionId}`);
  if (!res.ok) {
    throw new Error("Failed to fetch session status.");
  }
  return res.json(); // Session object
}

// Polls a session until it's completed or failed.
// onUpdate is called on every poll tick with the current session object.
export async function pollSession(sessionId, onUpdate, intervalMs = 3000, maxAttempts = 40) {
  for (let attempt = 0; attempt < maxAttempts; attempt++) {
    const session = await getSession(sessionId);
    onUpdate(session);
    if (session.status === "completed" || session.status === "failed") {
      return session;
    }
    await new Promise((resolve) => setTimeout(resolve, intervalMs));
  }
  throw new Error("Analysis is taking longer than expected. Please check back shortly.");
}
