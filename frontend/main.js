const API_BASE = "http://localhost:8000";

const agentForm = document.querySelector("#agent-form");
const transactionForm = document.querySelector("#transaction-form");
const agentSelect = transactionForm.querySelector("select[name=agent_id]");
const agentsTableBody = document.querySelector("#agents-table tbody");
const transactionsTableBody = document.querySelector("#transactions-table tbody");
const summaryTableBody = document.querySelector("#summary-table tbody");
const grandTotalSales = document.querySelector("#grand-total-sales");
const grandTotalCommission = document.querySelector("#grand-total-commission");

async function fetchJSON(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed with ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}

function formatCurrency(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value ?? 0);
}

function formatPercent(value) {
  if (value === null || value === undefined) return "-";
  return `${Number(value).toFixed(2)}%`;
}

function hydrateAgentSelect(agents) {
  agentSelect.innerHTML = "";
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = "Select an agent";
  placeholder.disabled = true;
  placeholder.selected = true;
  agentSelect.appendChild(placeholder);
  agents.forEach((agent) => {
    const option = document.createElement("option");
    option.value = agent.id;
    option.textContent = `${agent.name} (${formatPercent(agent.commission_rate)})`;
    agentSelect.appendChild(option);
  });
}

function renderAgents(agents) {
  agentsTableBody.innerHTML = "";
  agents.forEach((agent) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${agent.name}</td>
      <td>${agent.brokerage ?? "-"}</td>
      <td>${formatPercent(agent.commission_rate)}</td>
    `;
    agentsTableBody.appendChild(row);
  });
}

function renderTransactions(transactions) {
  transactionsTableBody.innerHTML = "";
  transactions.forEach((tx) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${tx.property_address}</td>
      <td>${new Date(tx.closing_date).toLocaleDateString()}</td>
      <td>${tx.agent_name}</td>
      <td>${formatCurrency(tx.sale_price)}</td>
      <td>${formatCurrency(tx.commission_amount)}</td>
    `;
    transactionsTableBody.appendChild(row);
  });
}

function renderSummary(summary) {
  summaryTableBody.innerHTML = "";
  summary.totals.forEach((row) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${row.agent_name}</td>
      <td>${row.brokerage ?? "-"}</td>
      <td>${row.transaction_count}</td>
      <td>${formatCurrency(row.total_sales)}</td>
      <td>${formatCurrency(row.total_commission)}</td>
    `;
    summaryTableBody.appendChild(tr);
  });
  grandTotalSales.textContent = formatCurrency(summary.grand_total_sales);
  grandTotalCommission.textContent = formatCurrency(summary.grand_total_commission);
}

async function refreshAll() {
  try {
    const [agents, transactions, summary] = await Promise.all([
      fetchJSON(`${API_BASE}/agents`),
      fetchJSON(`${API_BASE}/transactions`),
      fetchJSON(`${API_BASE}/reports/summary`),
    ]);
    renderAgents(agents);
    hydrateAgentSelect(agents);
    renderTransactions(transactions);
    renderSummary(summary);
  } catch (error) {
    console.error(error);
    alert(`Failed to load data: ${error.message}`);
  }
}

agentForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(agentForm);
  const payload = Object.fromEntries(formData.entries());
  payload.commission_rate = Number(payload.commission_rate);
  try {
    await fetchJSON(`${API_BASE}/agents`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    agentForm.reset();
    await refreshAll();
  } catch (error) {
    console.error(error);
    alert(`Unable to save agent: ${error.message}`);
  }
});

transactionForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(transactionForm);
  const payload = Object.fromEntries(formData.entries());
  payload.sale_price = Number(payload.sale_price);
  payload.agent_id = Number(payload.agent_id);
  payload.commission_rate = payload.commission_rate
    ? Number(payload.commission_rate)
    : null;
  try {
    await fetchJSON(`${API_BASE}/transactions`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    transactionForm.reset();
    await refreshAll();
  } catch (error) {
    console.error(error);
    alert(`Unable to log transaction: ${error.message}`);
  }
});

refreshAll();
