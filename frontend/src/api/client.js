const API = import.meta.env.VITE_API_URL || "/api/v1";

export async function fetchDashboard() {
  const res = await fetch(`${API}/dashboard`);
  if (!res.ok) throw new Error("dashboard fetch failed");
  return res.json();
}

export async function fetchRuns() {
  const res = await fetch(`${API}/pipeline`);
  if (!res.ok) throw new Error("runs fetch failed");
  return res.json();
}

export async function triggerPipeline(repoId) {
  const res = await fetch(`${API}/repos/${repoId}/pipeline`, { method: "POST" });
  if (!res.ok) throw new Error("trigger failed");
  return res.json();
}

export async function analyzeRepo(repoId) {
  const res = await fetch(`${API}/repos/${repoId}/analyze`, { method: "POST" });
  if (!res.ok) throw new Error("analyze failed");
  return res.json();
}

export async function createRepo(name, url) {
  const res = await fetch(`${API}/repos`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, url }),
  });
  if (!res.ok) throw new Error("create repo failed");
  return res.json();
}
