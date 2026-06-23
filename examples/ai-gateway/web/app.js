/*
  AI Gateway learning workbench.

  Comment format:
  - Sequence XX: maps browser code to docs/diagrams/ai-gateway/code-calling-sequence.md.
  - Purpose: explains why the function exists in the gateway walkthrough.
*/

// DOM references are collected once so the rest of the file can read like a
// small controller: build request, send request, render response, refresh audit.
const els = {
  healthDot: document.getElementById("healthDot"),
  healthText: document.getElementById("healthText"),
  tenantId: document.getElementById("tenantId"),
  appId: document.getElementById("appId"),
  qualityTier: document.getElementById("qualityTier"),
  requestedModel: document.getElementById("requestedModel"),
  cacheMode: document.getElementById("cacheMode"),
  maxOutputTokens: document.getElementById("maxOutputTokens"),
  task: document.getElementById("task"),
  content: document.getElementById("content"),
  sendBtn: document.getElementById("sendBtn"),
  refreshAuditBtn: document.getElementById("refreshAuditBtn"),
  flowSteps: document.getElementById("flowSteps"),
  statusBadge: document.getElementById("statusBadge"),
  routeMetric: document.getElementById("routeMetric"),
  providerMetric: document.getElementById("providerMetric"),
  tokenMetric: document.getElementById("tokenMetric"),
  costMetric: document.getElementById("costMetric"),
  routesList: document.getElementById("routesList"),
  responseJson: document.getElementById("responseJson"),
  traceId: document.getElementById("traceId"),
  auditRows: document.getElementById("auditRows")
};

// Each scenario is a concrete gateway lesson. The payloads intentionally trigger
// different branches in GatewayService.handle: success, budget denial, model
// denial, human review, fallback, and cache hit.
const scenarioPayloads = {
  happy: {
    tenantId: "tnt_demo",
    qualityTier: "standard",
    requestedModel: "",
    cacheMode: "read_write",
    maxOutputTokens: 200,
    task: "summarize this support conversation",
    content: "Customer asked for order status and refund timing."
  },
  budget: {
    tenantId: "tnt_demo",
    qualityTier: "standard",
    requestedModel: "",
    cacheMode: "none",
    maxOutputTokens: 1500000,
    task: "summarize this support conversation",
    content: "Customer asked for order status and refund timing."
  },
  model: {
    tenantId: "tnt_restricted",
    qualityTier: "standard",
    requestedModel: "mock-large",
    cacheMode: "none",
    maxOutputTokens: 200,
    task: "draft an internal note",
    content: "Use the requested premium model even though this tenant is restricted."
  },
  review: {
    tenantId: "tnt_demo",
    qualityTier: "standard",
    requestedModel: "",
    cacheMode: "none",
    maxOutputTokens: 200,
    task: "medical diagnosis for patient symptoms",
    content: "Patient reports dizziness and chest pain."
  },
  fallback: {
    tenantId: "tnt_demo",
    qualityTier: "standard",
    requestedModel: "",
    cacheMode: "none",
    maxOutputTokens: 200,
    task: "summarize this support conversation",
    content: "simulate-provider-failure"
  },
  cache: {
    tenantId: "tnt_demo",
    qualityTier: "fast",
    requestedModel: "",
    cacheMode: "read_write",
    maxOutputTokens: 200,
    task: "summarize this support conversation",
    content: "Cache demonstration request with stable input."
  }
};

function requestId() {
  // Purpose: give each manual request a unique ID while keeping it readable in
  // the response JSON and audit table.
  return "req_" + Date.now().toString(36);
}

function headers() {
  // Sequence 01 support: these headers are consumed by `resolve_identity`.
  // Changing tenant/app/scope here changes the Auth and Policy steps.
  return {
    "Authorization": "Bearer test-token",
    "X-Tenant-Id": els.tenantId.value,
    "X-App-Id": els.appId.value,
    "X-Scopes": "organization-ai-gateway:execute",
    "Content-Type": "application/json"
  };
}

function payload(id = requestId()) {
  // Sequence 01 support: convert current form state into the JSON contract that
  // `GatewayRequest.from_dict` normalizes on the Python side.
  const requestedModel = els.requestedModel.value || null;
  return {
    tenant_id: els.tenantId.value,
    user_id: "usr_1",
    request_id: id,
    input: {
      task: els.task.value,
      content: els.content.value,
      constraints: {
        latency_budget_ms: 3000,
        max_output_tokens: Number(els.maxOutputTokens.value)
      }
    },
    options: {
      quality_tier: els.qualityTier.value,
      requested_model: requestedModel,
      allow_degraded: true,
      cache_mode: els.cacheMode.value,
      max_output_tokens: Number(els.maxOutputTokens.value)
    }
  };
}

function setScenario(name) {
  // Purpose: load one known lesson into the form without sending it yet.
  const scenario = scenarioPayloads[name];
  els.tenantId.value = scenario.tenantId;
  els.qualityTier.value = scenario.qualityTier;
  els.requestedModel.value = scenario.requestedModel;
  els.cacheMode.value = scenario.cacheMode;
  els.maxOutputTokens.value = scenario.maxOutputTokens;
  els.task.value = scenario.task;
  els.content.value = scenario.content;
}

async function checkHealth() {
  // Purpose: verify the local Python server is reachable before the learner
  // starts sending gateway requests.
  try {
    const response = await fetch("/health");
    if (!response.ok) throw new Error("health check failed");
    els.healthDot.className = "dot ok";
    els.healthText.textContent = "Online";
  } catch {
    els.healthDot.className = "dot fail";
    els.healthText.textContent = "Offline";
  }
}

async function loadConfig() {
  // Purpose: read non-secret route and tenant policy configuration so the UI can
  // show which routes the gateway may choose.
  const response = await fetch("/v1/gateway/config");
  const config = await response.json();
  renderRoutes(config.routes || []);
}

async function loadAudit() {
  // Purpose: read recent audit events written by `GatewayService._audit`.
  const response = await fetch("/v1/gateway/audit");
  const payload = await response.json();
  renderAudit(payload.events || []);
}

async function sendGatewayRequest(customPayload = null) {
  // Sequence 01: submit the model request to `GatewayHandler.do_POST`.
  const body = customPayload || payload();
  const response = await fetch("/v1/gateway/chat", {
    method: "POST",
    headers: headers(),
    body: JSON.stringify(body)
  });

  // Sequence 27-28: receive JSON, render the decision flow/response, then
  // refresh audit so the latest terminal decision is visible.
  const result = await response.json();
  renderResponse(result);
  await loadAudit();
  return result;
}

async function runScenario(name) {
  // Purpose: execute a named scenario from the scenario buttons.
  setScenario(name);

  // The cache scenario sends the exact same request twice. The first request
  // writes the cache; the second should show Cache=hit and Provider=skipped.
  if (name === "cache") {
    const id = requestId();
    const first = payload(id);
    await sendGatewayRequest(first);
    await sendGatewayRequest(first);
    return;
  }
  await sendGatewayRequest();
}

function renderResponse(result) {
  // Sequence 28: render the final GatewayResponse returned by Python.
  els.responseJson.textContent = JSON.stringify(result, null, 2);
  els.statusBadge.textContent = result.status || "unknown";
  els.statusBadge.className = "badge " + (result.status || "");
  els.traceId.textContent = result.observability?.trace_id || "trace unavailable";

  const route = result.route || {};
  els.routeMetric.textContent = route.route_id || "-";
  els.providerMetric.textContent = route.provider || "-";
  const usage = result.usage || { input_tokens: 0, output_tokens: 0 };
  els.tokenMetric.textContent = String((usage.input_tokens || 0) + (usage.output_tokens || 0));
  els.costMetric.textContent = "$" + Number(result.cost?.estimated_usd || 0).toFixed(6);

  renderFlow(result.observability?.decision_flow || []);
}

function renderFlow(steps) {
  // Sequence 28: show the service-generated step list as the gateway path:
  // Auth, Policy, Budget, Route, Cache, Provider, Audit.
  if (!steps.length) {
    els.flowSteps.innerHTML = "";
    return;
  }
  els.flowSteps.innerHTML = steps.map(step => `
    <div class="step ${escapeHtml(step.status)}">
      <strong>${escapeHtml(step.name)}</strong>
      <code>${escapeHtml(step.status)}</code>
      <span>${escapeHtml(step.detail)}</span>
    </div>
  `).join("");
}

function renderRoutes(routes) {
  // Purpose: show the route table from `GatewayService.config_snapshot`.
  els.routesList.innerHTML = routes.map(route => `
    <div class="route-row">
      <strong>${escapeHtml(route.route_id)}</strong>
      <span>${escapeHtml(route.provider)} / ${escapeHtml(route.model)}</span>
      <code>${escapeHtml(route.quality_tier)}</code>
    </div>
  `).join("");
}

function renderAudit(events) {
  // Purpose: show the most recent terminal decisions, newest first.
  const recent = [...events].reverse().slice(0, 12);
  els.auditRows.innerHTML = recent.map(event => `
    <tr>
      <td>${escapeHtml(event.request_id)}</td>
      <td>${escapeHtml(event.action)}</td>
      <td>${escapeHtml((event.decision?.reason_codes || []).join(", ") || (event.decision?.allowed ? "allowed" : "denied"))}</td>
      <td>${escapeHtml(String(event.latency_ms ?? "-"))} ms</td>
    </tr>
  `).join("");
}

function escapeHtml(value) {
  // Purpose: protect the workbench DOM when rendering model output, audit reason
  // codes, and route metadata.
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll("\"", "&quot;")
    .replaceAll("'", "&#039;");
}

// Scenario buttons are declarative in HTML via `data-scenario`; this binds each
// one to the scenario runner above.
document.querySelectorAll("[data-scenario]").forEach(button => {
  button.addEventListener("click", () => runScenario(button.dataset.scenario));
});

// Manual controls for custom requests and audit refresh.
els.sendBtn.addEventListener("click", () => sendGatewayRequest());
els.refreshAuditBtn.addEventListener("click", () => loadAudit());

// Initial page load: verify server state, load route/audit data, and prefill the
// happy-path scenario so the learner can send a request immediately.
checkHealth();
loadConfig();
loadAudit();
setScenario("happy");

// Before any request runs, show the same step names that the service will later
// return with real statuses.
renderFlow([
  { name: "Auth", status: "skipped", detail: "waiting for request" },
  { name: "Policy", status: "skipped", detail: "waiting for request" },
  { name: "Budget", status: "skipped", detail: "waiting for request" },
  { name: "Route", status: "skipped", detail: "waiting for request" },
  { name: "Cache", status: "skipped", detail: "waiting for request" },
  { name: "Provider", status: "skipped", detail: "waiting for request" },
  { name: "Audit", status: "skipped", detail: "waiting for request" }
]);
