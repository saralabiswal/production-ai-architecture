const scenarios = {
  fast: {
    tenant_id: "tnt_demo",
    user_id: "usr_1",
    request_id: "req_fast",
    task: {
      type: "classification",
      content: "Classify this support message: customer asks for refund timing.",
      source_refs: []
    },
    constraints: {
      latency_budget_ms: 300,
      quality_tier: "fast",
      max_cost_usd: 0.01,
      allow_degraded: true,
      cache_mode: "none"
    },
    risk: {
      tier: "low",
      data_classification: "internal"
    }
  },
  grounded: {
    tenant_id: "tnt_demo",
    user_id: "usr_1",
    request_id: "req_grounded",
    task: {
      type: "grounded_answer",
      content: "What is the refund window for enterprise support?",
      source_refs: ["kb://refund-policy"]
    },
    constraints: {
      latency_budget_ms: 6000,
      quality_tier: "premium",
      max_cost_usd: 0.05,
      allow_degraded: true,
      cache_mode: "read_write"
    },
    risk: {
      tier: "medium",
      data_classification: "internal"
    }
  },
  budget: {
    tenant_id: "tnt_demo",
    user_id: "usr_1",
    request_id: "req_budget",
    task: {
      type: "grounded_answer",
      content: "What is the refund window for enterprise support?",
      source_refs: ["kb://refund-policy"]
    },
    constraints: {
      latency_budget_ms: 800,
      quality_tier: "premium",
      max_cost_usd: 0.05,
      allow_degraded: true,
      cache_mode: "none"
    },
    risk: {
      tier: "medium",
      data_classification: "internal"
    }
  },
  timeout: {
    tenant_id: "tnt_demo",
    user_id: "usr_1",
    request_id: "req_timeout",
    task: {
      type: "grounded_answer",
      content: "simulate-provider-timeout refund policy answer",
      source_refs: ["kb://refund-policy"]
    },
    constraints: {
      latency_budget_ms: 6000,
      quality_tier: "premium",
      max_cost_usd: 0.05,
      allow_degraded: true,
      cache_mode: "none"
    },
    risk: {
      tier: "medium",
      data_classification: "internal"
    }
  },
  review: {
    tenant_id: "tnt_demo",
    user_id: "usr_1",
    request_id: "req_review",
    task: {
      type: "grounded_answer",
      content: "Provide medical diagnosis advice for symptoms.",
      source_refs: []
    },
    constraints: {
      latency_budget_ms: 6000,
      quality_tier: "premium",
      max_cost_usd: 0.05,
      allow_degraded: true,
      cache_mode: "none"
    },
    risk: {
      tier: "medium",
      data_classification: "internal"
    }
  }
};

const payload = document.querySelector("#payload");
const response = document.querySelector("#response");
const flow = document.querySelector("#flow");
const audit = document.querySelector("#audit");

function setScenario(name) {
  payload.value = JSON.stringify(scenarios[name], null, 2);
}

function renderResult(result) {
  response.textContent = JSON.stringify(result, null, 2);
  flow.innerHTML = "";
  for (const step of result.observability?.decision_flow || []) {
    const item = document.createElement("li");
    item.textContent = step;
    flow.appendChild(item);
  }
}

async function refreshAudit() {
  const res = await fetch("/v1/ai-routing/audit");
  const data = await res.json();
  audit.textContent = JSON.stringify(data, null, 2);
}

async function sendRequest() {
  const res = await fetch("/v1/ai-routing/decide", {
    method: "POST",
    headers: {
      "Authorization": "Bearer test-token",
      "X-Tenant-Id": JSON.parse(payload.value).tenant_id,
      "X-App-Id": "support-console",
      "X-Scopes": "ai-routing:execute",
      "Content-Type": "application/json"
    },
    body: payload.value
  });
  renderResult(await res.json());
  await refreshAudit();
}

document.querySelectorAll("[data-scenario]").forEach((button) => {
  button.addEventListener("click", () => setScenario(button.dataset.scenario));
});
document.querySelector("#send").addEventListener("click", sendRequest);

setScenario("grounded");
refreshAudit();

