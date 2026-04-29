import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
} from "recharts";
import { analyzeRepo, createRepo, fetchDashboard, fetchRuns, triggerPipeline } from "../api/client";

const STATUS_COLOR = {
  success: "#22c55e",
  failed: "#ef4444",
  queued: "#94a3b8",
  lint: "#3b82f6",
  test: "#3b82f6",
  build: "#3b82f6",
  deploy: "#3b82f6",
};

function MetricCard({ label, value }) {
  return (
    <div className="card metric">
      <span className="label">{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function AISuggestions({ findings }) {
  if (!findings?.length) {
    return <p className="muted">Run analyze on a repo to see suggestions here.</p>;
  }
  return (
    <ul className="findings">
      {findings.map((f, i) => (
        <li key={i} className={`sev-${f.severity}`}>
          <strong>{f.title}</strong>
          <p>{f.detail}</p>
          {f.suggestion && <code>{f.suggestion}</code>}
        </li>
      ))}
    </ul>
  );
}

export default function App() {
  const [metrics, setMetrics] = useState(null);
  const [runs, setRuns] = useState([]);
  const [findings, setFindings] = useState([]);
  const [repoName, setRepoName] = useState("");
  const [repoUrl, setRepoUrl] = useState("");
  const [lastRepoId, setLastRepoId] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    try {
      const [d, r] = await Promise.all([fetchDashboard(), fetchRuns()]);
      setMetrics(d);
      setRuns(r);
      setError("");
    } catch (e) {
      setError(e.message);
    }
  };

  useEffect(() => {
    load();
    const t = setInterval(load, 8000);
    return () => clearInterval(t);
  }, []);

  const chartData = runs.slice(0, 8).map((r) => ({
    id: `#${r.id}`,
    status: r.status === "success" ? 1 : r.status === "failed" ? -1 : 0,
  }));

  const successTrend = [
    { day: "Mon", rate: 82 },
    { day: "Tue", rate: 88 },
    { day: "Wed", rate: metrics?.success_rate ?? 90 },
    { day: "Thu", rate: 91 },
    { day: "Fri", rate: metrics?.success_rate ?? 87 },
  ];

  const handleAddRepo = async (e) => {
    e.preventDefault();
    const repo = await createRepo(repoName, repoUrl || null);
    setLastRepoId(repo.id);
    setRepoName("");
    setRepoUrl("");
    load();
  };

  const handleAnalyze = async () => {
    if (!lastRepoId) return;
    const result = await analyzeRepo(lastRepoId);
    setFindings(result.findings || []);
  };

  const handlePipeline = async () => {
    if (!lastRepoId) return;
    await triggerPipeline(lastRepoId);
    load();
  };

  return (
    <div className="layout">
      <header>
        <h1>AI DevOps</h1>
        <p className="muted">builds · deploys · code review hints</p>
      </header>

      {error && <div className="error">{error} — is the API up?</div>}

      <section className="grid metrics-row">
        <MetricCard label="Repos" value={metrics?.total_repos ?? "—"} />
        <MetricCard label="Runs today" value={metrics?.runs_today ?? "—"} />
        <MetricCard label="Success %" value={metrics ? `${metrics.success_rate}%` : "—"} />
        <MetricCard label="Open findings" value={metrics?.open_findings ?? "—"} />
      </section>

      <section className="grid two-col">
        <div className="card">
          <h2>Recent pipelines</h2>
          <table>
            <thead>
              <tr>
                <th>Run</th>
                <th>Repo</th>
                <th>Status</th>
                <th>Started</th>
              </tr>
            </thead>
            <tbody>
              {runs.slice(0, 10).map((r) => (
                <tr key={r.id}>
                  <td>#{r.id}</td>
                  <td>{r.repo_id}</td>
                  <td>
                    <span className="pill" style={{ background: STATUS_COLOR[r.status] || "#64748b" }}>
                      {r.status}
                    </span>
                  </td>
                  <td>{new Date(r.started_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card">
          <h2>AI suggestions</h2>
          <AISuggestions findings={findings} />
        </div>
      </section>

      <section className="grid two-col">
        <div className="card chart">
          <h2>Run outcomes</h2>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={chartData}>
              <XAxis dataKey="id" />
              <YAxis hide domain={[-1, 1]} />
              <Tooltip />
              <Bar dataKey="status" fill="#6366f1" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="card chart">
          <h2>Success rate (week)</h2>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={successTrend}>
              <XAxis dataKey="day" />
              <YAxis domain={[70, 100]} />
              <Tooltip />
              <Line type="monotone" dataKey="rate" stroke="#22c55e" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="card">
        <h2>Add repo</h2>
        <form className="inline-form" onSubmit={handleAddRepo}>
          <input placeholder="name (org/repo)" value={repoName} onChange={(e) => setRepoName(e.target.value)} required />
          <input placeholder="github url (optional)" value={repoUrl} onChange={(e) => setRepoUrl(e.target.value)} />
          <button type="submit">Save</button>
        </form>
        {lastRepoId && (
          <div className="actions">
            <button onClick={handleAnalyze}>Analyze code</button>
            <button onClick={handlePipeline}>Run pipeline</button>
          </div>
        )}
      </section>
    </div>
  );
}
