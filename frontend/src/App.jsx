import React, { useEffect, useState, useCallback } from "react";
import "./index.css";

// Resolve API base dynamically so dev/prod or different ports work.
const defaultApi = (() => {
  if (typeof window === "undefined") return "http://localhost:8001";
  const envBase = import.meta.env.VITE_API_BASE;
  const stored = window.localStorage.getItem("ea_api_base");
  if (envBase) return envBase;
  if (stored) return stored;
  const url = new URL(window.location.href);
  return url.origin.replace(/:[0-9]+$/, ":8001");
})();

// Toast Notification Component
function Toast({ message, type, onClose }) {
  useEffect(() => {
    const timer = setTimeout(onClose, 4000);
    return () => clearTimeout(timer);
  }, [onClose]);

  const icons = {
    success: "✓",
    error: "✕",
    info: "ℹ",
    warning: "⚠"
  };

  return (
    <div className={`toast toast-${type}`} onClick={onClose}>
      <span className="toast-icon">{icons[type] || icons.info}</span>
      <span className="toast-message">{message}</span>
      <button className="toast-close">×</button>
    </div>
  );
}

function ToastContainer({ toasts, removeToast }) {
  return (
    <div className="toast-container">
      {toasts.map(toast => (
        <Toast
          key={toast.id}
          message={toast.message}
          type={toast.type}
          onClose={() => removeToast(toast.id)}
        />
      ))}
    </div>
  );
}

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("ea_token") || "");
  const [me, setMe] = useState(null);
  const [loginUser, setLoginUser] = useState("admin");
  const [loginPass, setLoginPass] = useState("admin123");
  const [apiBase, setApiBase] = useState(defaultApi);

  const [orgs, setOrgs] = useState([]);
  const [projects, setProjects] = useState([]);
  const [projectId, setProjectId] = useState(localStorage.getItem("ea_project") || "");

  const [templates, setTemplates] = useState([]);
  const [packs, setPacks] = useState([]);
  const [rubrics, setRubrics] = useState([]);
  const [policies, setPolicies] = useState([]);

  const [selectedTplIds, setSelectedTplIds] = useState([]);
  const [selectedPack, setSelectedPack] = useState("");
  const [packName, setPackName] = useState("HLD+LLD+TSA Pack");
  const [selectedRubric, setSelectedRubric] = useState("");
  const [selectedPolicy, setSelectedPolicy] = useState("");
  const [goal, setGoal] = useState("");
  const [docsFile, setDocsFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  // Toast notifications
  const [toasts, setToasts] = useState([]);

  const showToast = useCallback((message, type = "info") => {
    const id = Date.now() + Math.random();
    setToasts(prev => [...prev, { id, message, type }]);
  }, []);

  const removeToast = useCallback((id) => {
    setToasts(prev => prev.filter(t => t.id !== id));
  }, []);

  // Admin forms
  const [newOrgName, setNewOrgName] = useState("My Org");
  const [newProjectOrg, setNewProjectOrg] = useState("");
  const [newProjectName, setNewProjectName] = useState("My Project");
  const [memUser, setMemUser] = useState("author");
  const [memRole, setMemRole] = useState("project_author");

  // Success states for visual feedback
  const [membershipSuccess, setMembershipSuccess] = useState(false);
  const [bootstrapSuccess, setBootstrapSuccess] = useState(false);

  function apiFetch(path, token, projectId, opts = {}, baseOverride) {
    const headers = opts.headers || {};
    if (token) headers["Authorization"] = `Bearer ${token}`;
    if (projectId) headers["X-Project-Id"] = projectId;
    const base = baseOverride || apiBase;
    return fetch(`${base}${path}`, { ...opts, headers });
  }

  async function loadMe() {
    if (!token) { setMe(null); return; }
    try {
      const res = await apiFetch("/auth/me", token, null);
      if (res.ok) {
        const j = await res.json();
        setMe(j);
      } else {
        // Token might be invalid
        logout();
      }
    } catch (e) {
      console.error("Failed to load user:", e);
    }
  }

  async function refreshMeta() {
    if (!token) return;
    const [o, p] = await Promise.all([
      apiFetch("/orgs", token, null).then(x => x.json()),
      apiFetch("/projects", token, null).then(x => x.json()),
    ]);
    setOrgs(o); setProjects(p);
    if (!newProjectOrg && o?.[0]?.org_id) setNewProjectOrg(o[0].org_id);
  }

  async function refreshProjectData() {
    if (!token || !projectId) return;
    const [t, pa, ru, po] = await Promise.all([
      apiFetch("/templates", token, projectId).then(x => x.json()),
      apiFetch("/template-packs", token, projectId).then(x => x.json()),
      apiFetch("/rubrics", token, projectId).then(x => x.json()),
      apiFetch("/policies", token, projectId).then(x => x.json()),
    ]);
    setTemplates(t); setPacks(pa); setRubrics(ru); setPolicies(po);
  }

  useEffect(() => { loadMe(); refreshMeta(); }, [token]);
  useEffect(() => { localStorage.setItem("ea_project", projectId || ""); refreshProjectData(); }, [projectId]);

  async function doLogin() {
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append("username", loginUser);
      fd.append("password", loginPass);
      const res = await fetch(`${apiBase}/auth/login`, { method: "POST", body: fd });
      const j = await res.json();
      if (j.access_token) {
        localStorage.setItem("ea_token", j.access_token);
        setToken(j.access_token);
        showToast("Welcome back! Login successful.", "success");
      } else {
        showToast("Login failed: Invalid credentials", "error");
      }
    } catch (e) {
      showToast("Login failed: Cannot connect to server", "error");
    }
    setLoading(false);
  }

  function logout() {
    localStorage.removeItem("ea_token");
    setToken("");
    setMe(null);
    showToast("You have been logged out", "info");
  }

  async function createOrg() {
    try {
      const fd = new FormData(); fd.append("name", newOrgName);
      const res = await apiFetch("/orgs/create", token, null, { method: "POST", body: fd });
      const j = await res.json();
      if (j.org_id) {
        await refreshMeta();
        showToast(`Organization "${newOrgName}" created successfully!`, "success");
      } else {
        showToast("Failed to create organization", "error");
      }
    } catch (e) {
      showToast("Error creating organization", "error");
    }
  }

  async function createProject() {
    try {
      const fd = new FormData();
      fd.append("org_id", newProjectOrg);
      fd.append("name", newProjectName);
      const res = await apiFetch("/projects/create", token, null, { method: "POST", body: fd });
      const j = await res.json();
      if (j.project_id) {
        await refreshMeta();
        showToast(`Project "${newProjectName}" created successfully!`, "success");
      } else {
        showToast("Failed to create project", "error");
      }
    } catch (e) {
      showToast("Error creating project", "error");
    }
  }

  async function setMembership() {
    if (!projectId) {
      showToast("Please select a project first", "warning");
      return;
    }
    try {
      const fd = new FormData();
      fd.append("username", memUser);
      fd.append("project_id", projectId);
      fd.append("role", memRole);
      const res = await apiFetch("/projects/membership", token, null, { method: "POST", body: fd });
      const j = await res.json();
      if (j.ok) {
        setMembershipSuccess(true);
        setTimeout(() => setMembershipSuccess(false), 3000);
        const roleName = memRole.replace("project_", "");
        showToast(`User "${memUser}" granted ${roleName} access`, "success");
      } else {
        showToast("Failed to set membership", "error");
      }
    } catch (e) {
      showToast("Error setting membership", "error");
    }
  }

  async function bootstrapProject() {
    if (!projectId) {
      showToast("Please select a project first", "warning");
      return;
    }
    setLoading(true);
    try {
      const res = await apiFetch(`/projects/${projectId}/bootstrap`, token, projectId, { method: "POST" });
      const j = await res.json();
      if (j.template_id || j.rubric_id || j.policy_id) {
        setBootstrapSuccess(true);
        setTimeout(() => setBootstrapSuccess(false), 3000);
        await refreshProjectData();
        showToast("Project bootstrapped with templates, rubric & policy!", "success");
      } else if (j.error) {
        showToast(`Bootstrap failed: ${j.error}`, "error");
      } else {
        await refreshProjectData();
        showToast("Bootstrap completed", "success");
      }
    } catch (e) {
      showToast("Error bootstrapping project", "error");
    }
    setLoading(false);
  }

  async function uploadTemplate(file, doc_type, sections, diagrams) {
    const fd = new FormData();
    fd.append("file", file);
    fd.append("doc_type", doc_type);
    fd.append("required_sections", sections);
    fd.append("required_diagrams", diagrams);
    const res = await apiFetch(`/templates/upload`, token, projectId, { method: "POST", body: fd });
    const j = await res.json();
    if (j.template_id) {
      showToast(`Template "${file.name}" uploaded`, "success");
    }
    return j;
  }

  async function uploadRubric(file) {
    const fd = new FormData(); fd.append("file", file);
    const res = await apiFetch(`/rubrics/upload`, token, projectId, { method: "POST", body: fd });
    const j = await res.json();
    if (j.rubric_id) {
      showToast(`Rubric "${file.name}" uploaded`, "success");
    }
    return j;
  }

  async function uploadPolicy(file) {
    const fd = new FormData(); fd.append("file", file);
    const res = await apiFetch(`/policies/upload`, token, projectId, { method: "POST", body: fd });
    const j = await res.json();
    if (j.policy_id) {
      showToast(`Policy "${file.name}" uploaded`, "success");
    }
    return j;
  }

  async function createPack() {
    if (selectedTplIds.length === 0) {
      showToast("Please select templates first", "warning");
      return;
    }
    try {
      const fd = new FormData();
      fd.append("name", packName);
      fd.append("template_ids", selectedTplIds.join(","));
      const res = await apiFetch(`/template-packs/create`, token, projectId, { method: "POST", body: fd });
      const j = await res.json();
      if (j.pack_id) {
        await refreshProjectData();
        showToast(`Pack "${packName}" created`, "success");
        setSelectedTplIds([]);
      } else {
        showToast("Failed to create pack", "error");
      }
    } catch (e) {
      showToast("Error creating pack", "error");
    }
  }

  async function generate() {
    if (!goal.trim()) {
      showToast("Please enter a generation goal", "warning");
      return;
    }
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append("goal", goal);
      fd.append("rubric_id", selectedRubric);
      if (selectedPack) fd.append("pack_id", selectedPack);
      else if (selectedTplIds.length) fd.append("template_ids", selectedTplIds.join(","));
      if (docsFile) fd.append("docs", docsFile);
      const res = await apiFetch(`/generate`, token, projectId, { method: "POST", body: fd });
      const j = await res.json();
      if (j.run_id) {
        setResult(j);
        showToast("Generation complete! Download ready.", "success");
      } else {
        showToast("Generation failed", "error");
      }
    } catch (e) {
      showToast("Error during generation", "error");
    }
    setLoading(false);
  }

  async function publishRun() {
    if (!result?.run_id) {
      showToast("Please generate first", "warning");
      return;
    }
    try {
      const fd = new FormData(); fd.append("policy_id", selectedPolicy);
      const res = await apiFetch(`/runs/${result.run_id}/publish`, token, projectId, { method: "POST", body: fd });
      const j = await res.json();
      if (j.ok) {
        window.open(`${apiBase}${j.download}`, "_blank");
        showToast("Published successfully!", "success");
      } else {
        showToast(`Publish failed: ${j.reasons?.join(", ") || "Policy check failed"}`, "error");
      }
    } catch (e) {
      showToast("Error publishing", "error");
    }
  }

  // Login Screen
  if (!token) {
    return (
      <>
        <ToastContainer toasts={toasts} removeToast={removeToast} />
        <div className="login-container">
          <div className="login-card fade-in">
            <div className="login-header">
              <div className="login-logo">⚡</div>
              <h1 className="login-title">Enterprise Autopilot</h1>
              <p className="login-subtitle">AI-powered document generation platform</p>
            </div>

            <div className="flex-col">
              <div className="form-group">
                <label className="form-label">API Endpoint</label>
                <input
                  className="form-input"
                  value={apiBase}
                  onChange={(e) => { const v = e.target.value; setApiBase(v); localStorage.setItem("ea_api_base", v); }}
                  placeholder="http://localhost:8001"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Username</label>
                <input
                  className="form-input"
                  value={loginUser}
                  onChange={(e) => setLoginUser(e.target.value)}
                  placeholder="Enter username"
                />
              </div>

              <div className="form-group">
                <label className="form-label">Password</label>
                <input
                  className="form-input"
                  value={loginPass}
                  onChange={(e) => setLoginPass(e.target.value)}
                  placeholder="Enter password"
                  type="password"
                  onKeyDown={(e) => e.key === "Enter" && doLogin()}
                />
              </div>

              <button className="btn btn-primary" onClick={doLogin} disabled={loading} style={{ width: "100%", marginTop: 8 }}>
                {loading ? "Signing in..." : "Sign In"}
              </button>
            </div>

            <div className="login-hint">
              <strong>Demo credentials:</strong><br />
              admin/admin123 • author/author123 • reviewer/reviewer123
            </div>
          </div>
        </div>
      </>
    );
  }

  // Main Dashboard
  return (
    <>
      <ToastContainer toasts={toasts} removeToast={removeToast} />
      <div className="app-container">
        {/* Header */}
        <header className="app-header">
          <h1 className="app-title">Enterprise Autopilot V9</h1>
          <div className="user-info">
            <div className="user-badge">
              👤 <strong>{me?.username}</strong> • {me?.role}
            </div>
            <button className="btn btn-danger" onClick={logout}>Logout</button>
          </div>
        </header>

        {/* Admin Wizard */}
        {me?.role === "admin" && (
          <div className="card fade-in">
            <div className="card-header">
              <span className="card-icon">🛠️</span>
              <h2 className="card-title">Admin Wizard</h2>
            </div>

            <div className="flex-col gap-md">
              <div className="flex-row">
                <input className="form-input" style={{ maxWidth: 200 }} value={newOrgName} onChange={(e) => setNewOrgName(e.target.value)} placeholder="Organization name" />
                <button className="btn btn-secondary" onClick={createOrg}>Create Org</button>
              </div>

              <div className="flex-row">
                <select className="form-select" style={{ maxWidth: 200 }} value={newProjectOrg} onChange={(e) => setNewProjectOrg(e.target.value)}>
                  <option value="">Select organization</option>
                  {orgs.map(o => <option key={o.org_id} value={o.org_id}>{o.name}</option>)}
                </select>
                <input className="form-input" style={{ maxWidth: 200 }} value={newProjectName} onChange={(e) => setNewProjectName(e.target.value)} placeholder="Project name" />
                <button className="btn btn-secondary" onClick={createProject}>Create Project</button>
                <button className="btn btn-ghost" onClick={refreshMeta}>↻ Refresh</button>
              </div>

              <div className="section-divider"><span>Membership & Bootstrap</span></div>

              <div className="flex-row">
                <input className="form-input" style={{ maxWidth: 150 }} value={memUser} onChange={(e) => setMemUser(e.target.value)} placeholder="Username" />
                <select className="form-select" style={{ maxWidth: 180 }} value={memRole} onChange={(e) => setMemRole(e.target.value)}>
                  <option value="project_viewer">Viewer</option>
                  <option value="project_author">Author</option>
                  <option value="project_reviewer">Reviewer</option>
                  <option value="project_admin">Admin</option>
                </select>
                <button
                  className={`btn ${membershipSuccess ? "btn-success" : "btn-secondary"}`}
                  onClick={setMembership}
                >
                  {membershipSuccess ? "✓ Membership Set" : "Set Membership"}
                </button>
                <button
                  className={`btn ${bootstrapSuccess ? "btn-success" : "btn-primary"}`}
                  onClick={bootstrapProject}
                  disabled={loading}
                >
                  {loading ? "⏳ Bootstrapping..." : bootstrapSuccess ? "✓ Bootstrapped" : "🚀 Bootstrap Project"}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Project Workspace */}
        <div className="card fade-in">
          <div className="card-header">
            <span className="card-icon">📁</span>
            <h2 className="card-title">Project Workspace</h2>
          </div>

          <div className="flex-row">
            <select className="form-select" style={{ maxWidth: 300 }} value={projectId} onChange={(e) => setProjectId(e.target.value)}>
              <option value="">Select a project</option>
              {projects.map(p => <option key={p.project_id} value={p.project_id}>{p.name}</option>)}
            </select>
            <button className="btn btn-ghost" onClick={refreshMeta}>↻ Refresh</button>
            <button className="btn btn-secondary" onClick={refreshProjectData} disabled={!projectId}>↻ Refresh Data</button>
          </div>

          {!projectId && <p className="card-note mt-md">Select a project to manage templates, rubrics, and policies.</p>}
        </div>

        {/* Templates & Policies */}
        {projectId && (
          <>
            <div className="card fade-in">
              <div className="card-header">
                <span className="card-icon">📄</span>
                <h2 className="card-title">Templates & Policies</h2>
              </div>

              <div className="grid-2">
                {/* Templates */}
                <div>
                  <h3 style={{ marginBottom: 12 }}>📑 Templates</h3>
                  <div className="template-grid">
                    {templates.map(t => {
                      const checked = selectedTplIds.includes(t.template_id);
                      return (
                        <label key={t.template_id} className={`template-card ${checked ? "selected" : ""}`}>
                          <input
                            type="checkbox"
                            checked={checked}
                            onChange={(e) => setSelectedTplIds(prev => e.target.checked ? [...prev, t.template_id] : prev.filter(x => x !== t.template_id))}
                          />
                          <div className="template-info">
                            <div className="template-type">{t.doc_type}</div>
                            <div className="template-name">{t.filename}</div>
                            <div className="template-id">{t.template_id}</div>
                          </div>
                        </label>
                      );
                    })}
                  </div>
                  <div className="form-file mt-md">
                    <input type="file" onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (!f) return;
                      uploadTemplate(f, "GENERIC", "", "").then(() => refreshProjectData());
                    }} />
                  </div>
                </div>

                {/* Rubrics & Policies */}
                <div className="flex-col">
                  <div>
                    <h3 style={{ marginBottom: 12 }}>📋 Rubrics</h3>
                    <div className="flex-row gap-sm">
                      <select className="form-select" value={selectedRubric} onChange={(e) => setSelectedRubric(e.target.value)}>
                        <option value="">No rubric selected</option>
                        {rubrics.map(r => <option key={r.rubric_id} value={r.rubric_id}>{r.filename}</option>)}
                      </select>
                    </div>
                    <div className="form-file mt-sm">
                      <input type="file" onChange={(e) => {
                        const f = e.target.files?.[0]; if (!f) return;
                        uploadRubric(f).then(() => refreshProjectData());
                      }} />
                    </div>
                  </div>

                  <div>
                    <h3 style={{ marginBottom: 12 }}>📜 Policies</h3>
                    <div className="flex-row gap-sm">
                      <select className="form-select" value={selectedPolicy} onChange={(e) => setSelectedPolicy(e.target.value)}>
                        <option value="">No policy selected</option>
                        {policies.map(p => <option key={p.policy_id} value={p.policy_id}>{p.filename}</option>)}
                      </select>
                    </div>
                    <div className="form-file mt-sm">
                      <input type="file" onChange={(e) => {
                        const f = e.target.files?.[0]; if (!f) return;
                        uploadPolicy(f).then(() => refreshProjectData());
                      }} />
                    </div>
                  </div>

                  <div>
                    <h3 style={{ marginBottom: 12 }}>📦 Template Packs</h3>
                    <div className="flex-row gap-sm">
                      <select className="form-select" value={selectedPack} onChange={(e) => setSelectedPack(e.target.value)}>
                        <option value="">No pack selected</option>
                        {packs.map(p => <option key={p.pack_id} value={p.pack_id}>{p.name}</option>)}
                      </select>
                      <input className="form-input" style={{ maxWidth: 180 }} value={packName} onChange={(e) => setPackName(e.target.value)} placeholder="Pack name" />
                      <button className="btn btn-secondary" onClick={createPack}>Create Pack</button>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Generate Section */}
            <div className="card fade-in">
              <div className="card-header">
                <span className="card-icon">🚀</span>
                <h2 className="card-title">Generate & Publish</h2>
              </div>

              <div className="form-group">
                <label className="form-label">Generation Goal / Instructions</label>
                <textarea
                  className="form-textarea"
                  rows={6}
                  value={goal}
                  onChange={(e) => setGoal(e.target.value)}
                  placeholder="Describe what you want to generate..."
                />
              </div>

              <div className="form-group">
                <label className="form-label">Supporting Documents (optional)</label>
                <div className="form-file">
                  <input type="file" onChange={(e) => setDocsFile(e.target.files?.[0] || null)} />
                </div>
              </div>

              <button className="btn btn-success" onClick={generate} disabled={loading || !goal}>
                {loading ? "⏳ Generating..." : "⚡ Generate"}
              </button>

              {result && (
                <div className="result-box">
                  <div className="result-label">✓ Generation Complete</div>
                  <div className="result-id">Run ID: {result.run_id}</div>
                  <div className="result-actions">
                    <a
                      href={`${apiBase}${result.downloads?.bundle_zip}?token=${token}&project_id=${projectId}`}
                      target="_blank"
                      rel="noreferrer"
                      className="btn btn-primary"
                    >
                      📥 Download Bundle
                    </a>
                    <button className="btn btn-secondary" onClick={publishRun}>
                      📤 Publish (Policy Gate)
                    </button>
                  </div>
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </>
  );
}
