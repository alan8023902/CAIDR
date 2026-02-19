const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8088";



export async function fetchMetrics() {
  const res = await fetch(`${API_BASE}/api/metrics/summary`);
  return res.json();
}

export async function fetchIssueDetail(issueId) {
  const res = await fetch(`${API_BASE}/api/ingest/issues/${issueId}`);
  return res.json();
}

export async function recommendCode(defectId) {
  const res = await fetch(`${API_BASE}/api/recommend/code?defect_id=${defectId}&top_k=5`);
  return res.json();
}

export async function recommendSolution(defectId) {
  const res = await fetch(`${API_BASE}/api/recommend/solution?defect_id=${defectId}&top_k=5`);
  return res.json();
}

export async function analyzeImpact(codeEntityId) {
  const res = await fetch(`${API_BASE}/api/analyze/impact?code_entity_id=${codeEntityId}&depth=2`);
  return res.json();
}

export async function buildGraph() {
  const res = await fetch(`${API_BASE}/api/graph/build`, { method: "POST" });
  return res.json();
}

export async function rebuildGraph() {
  const res = await fetch(`${API_BASE}/api/graph/rebuild`, { method: "POST" });
  return res.json();
}

export async function rollbackGraph() {
  const res = await fetch(`${API_BASE}/api/graph/rollback`, { method: "POST" });
  return res.json();
}

export async function previewGraph(limit = 200) {
  const res = await fetch(`${API_BASE}/api/graph/preview?limit=${limit}`);
  return res.json();
}

export async function submitFeedback(defectId, label) {
  const res = await fetch(`${API_BASE}/api/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ defect_id: defectId, label }),
  });
  return res.json();
}

export async function fetchConfigSummary() {
  const res = await fetch(`${API_BASE}/api/config/summary`);
  return res.json();
}

export async function queueStatus() {
  const res = await fetch(`${API_BASE}/api/tasks/queue`);
  return res.json();
}

export async function fetchQueueDetail(limit = 10) {
  const res = await fetch(`${API_BASE}/api/tasks/queue/detail?limit=${limit}`);
  return res.json();
}

export async function fetchWorkers() {
  const res = await fetch(`${API_BASE}/api/tasks/workers`);
  return res.json();
}

export async function submitPipeline(payload) {

  const res = await fetch(`${API_BASE}/api/tasks/pipeline`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return res.json();
}

export async function submitGraphIncremental(batchSize = 200, force = false) {
  const res = await fetch(
    `${API_BASE}/api/tasks/graph/incremental?batch_size=${batchSize}&force=${force}`,
    {
      method: "POST",
    }
  );
  return res.json();
}


export async function submitTrain() {
  const res = await fetch(`${API_BASE}/api/tasks/train`, { method: "POST" });
  return res.json();
}


export async function fetchTaskStatus(taskId) {
  const res = await fetch(`${API_BASE}/api/tasks/status/${taskId}`);
  return res.json();
}

export async function fetchRecentTasks() {
  const res = await fetch(`${API_BASE}/api/tasks/recent`);
  return res.json();
}



