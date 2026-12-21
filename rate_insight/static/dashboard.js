// Rate Insight dashboard: reads the API and draws the page.

const KEY_CURRENCIES = ["USD", "EUR", "GBP"];
const state = { changes: [], history: [] };
const charts = {};

// ---------- Small helpers ----------

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

async function getJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`${url} returned ${response.status}`);
  }
  return response.json();
}

// Builds an element. Text goes in through textContent, never innerHTML.
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function formatDate(isoDate, options = { day: "numeric", month: "short" }) {
  return new Date(`${isoDate}T00:00:00`).toLocaleDateString("en-GB", options);
}

function formatRate(value) {
  if (value === null) return "–";
  return value.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 4 });
}

function formatPct(value) {
  return `${value > 0 ? "+" : ""}${value.toFixed(2)}%`;
}

function showStatus(message) {
  const status = document.getElementById("status");
  status.textContent = message;
  status.hidden = false;
}

function renderTable(id, headers, rows) {
  const headRow = el("tr");
  headers.forEach((header) => headRow.append(el("th", "", header)));
  const head = el("thead");
  head.append(headRow);

  const body = el("tbody");
  rows.forEach((cells) => {
    const row = el("tr");
    cells.forEach((cell) => row.append(el("td", "", cell)));
    body.append(row);
  });

  document.getElementById(id).replaceChildren(head, body);
}

// ---------- Charts ----------

function applyChartTheme() {
  Chart.defaults.locale = "en-US"; // axis numbers match the rest of the page: 51.25, not 51,25
  Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
  Chart.defaults.color = cssVar("--text-secondary");
  Chart.defaults.borderColor = cssVar("--grid");
}

// Draws a vertical hairline at the hovered day, so the reader aims at a date, not at a thin line.
const crosshair = {
  id: "crosshair",
  beforeDatasetsDraw(chart) {
    const active = chart.tooltip.getActiveElements();
    if (active.length === 0) return;
    const { ctx, chartArea } = chart;
    const x = active[0].element.x;
    ctx.save();
    ctx.strokeStyle = cssVar("--axis");
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(x, chartArea.top);
    ctx.lineTo(x, chartArea.bottom);
    ctx.stroke();
    ctx.restore();
  },
};

function renderTiles() {
  const tiles = document.getElementById("tiles");
  tiles.replaceChildren();
  for (const code of KEY_CURRENCIES) {
    const change = state.changes.find((row) => row.currency_code === code);
    if (!change) continue;
    const arrow = change.change_pct > 0 ? "▲" : change.change_pct < 0 ? "▼" : "■";
    const tile = el("article", "tile");
    tile.append(
      el("p", "tile-label", `${code}/TRY selling`),
      el("p", "tile-value", formatRate(change.forex_selling)),
      el("p", "tile-delta", `${arrow} ${formatPct(change.change_pct)} vs previous bulletin`),
    );
    tiles.append(tile);
  }
}

function drawChanges() {
  const changes = state.changes;
  const up = cssVar("--up");
  const down = cssVar("--down");

  // One row per currency, plus room for the axis labels.
  document.getElementById("changes-box").style.height = `${changes.length * 24 + 40}px`;

  charts.changes?.destroy();
  charts.changes = new Chart(document.getElementById("changes-chart"), {
    type: "bar",
    data: {
      labels: changes.map((row) => row.currency_code),
      datasets: [{
        data: changes.map((row) => row.change_pct),
        backgroundColor: changes.map((row) => (row.change_pct > 0 ? up : down)),
        borderRadius: 4,
        maxBarThickness: 16,
      }],
    },
    options: {
      indexAxis: "y",
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          displayColors: false,
          callbacks: {
            label: (context) => {
              const row = changes[context.dataIndex];
              return `${formatPct(row.change_pct)}  (${formatRate(row.previous_selling)} → ${formatRate(row.forex_selling)})`;
            },
          },
        },
      },
      scales: {
        x: {
          ticks: { callback: (value) => `${value}%` },
          grid: { color: (context) => cssVar(context.tick.value === 0 ? "--axis" : "--grid") },
        },
        y: { grid: { display: false } },
      },
    },
  });

  renderTable(
    "changes-table",
    ["Currency", "Previous", "Latest", "Change"],
    changes.map((row) => [
      row.currency_code,
      formatRate(row.previous_selling),
      formatRate(row.forex_selling),
      formatPct(row.change_pct),
    ]),
  );
}

function drawHistory() {
  const history = state.history;
  const { currency_code: code, unit } = history[0];
  const latest = history[history.length - 1];
  const accent = cssVar("--accent");

  document.getElementById("history-title").textContent = `${code}/TRY selling rate`;
  document.getElementById("history-subtitle").textContent =
    `TRY per ${unit} ${code} · ${history.length} bulletins · latest ${formatRate(latest.forex_selling)}`;

  charts.history?.destroy();
  charts.history = new Chart(document.getElementById("history-chart"), {
    type: "line",
    data: {
      labels: history.map((row) => formatDate(row.rate_date)),
      datasets: [{
        label: `${code}/TRY`,
        data: history.map((row) => row.forex_selling),
        borderColor: accent,
        backgroundColor: `${accent}1a`, // the same blue at 10% opacity
        fill: "start",
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 5,
        pointHoverBackgroundColor: accent,
        pointHoverBorderColor: cssVar("--surface"),
        pointHoverBorderWidth: 2,
      }],
    },
    options: {
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { display: false },
        tooltip: {
          displayColors: false,
          callbacks: { label: (context) => `${formatRate(context.parsed.y)} TRY` },
        },
      },
      scales: {
        x: { grid: { display: false }, ticks: { maxRotation: 0, autoSkipPadding: 16 } },
      },
    },
    plugins: [crosshair],
  });

  renderTable(
    "history-table",
    ["Date", "Buying", "Selling"],
    history.map((row) => [row.rate_date, formatRate(row.forex_buying), formatRate(row.forex_selling)]),
  );
}

// ---------- Loading data ----------

let latestRequest = 0;

async function loadHistory() {
  const request = ++latestRequest;
  const code = document.getElementById("currency").value;
  const days = document.getElementById("days").value;
  const card = document.getElementById("history-card");
  card.classList.add("loading"); // keep the old chart visible, dimmed, while the new data arrives
  try {
    const history = await getJson(`/rates/${code}/history?days=${days}`);
    if (request !== latestRequest) return; // the user already picked something else: drop this answer
    state.history = history;
    drawHistory();
  } catch (error) {
    showStatus(`Could not load the history of ${code}: ${error.message}`);
  } finally {
    if (request === latestRequest) card.classList.remove("loading");
  }
}

async function init() {
  try {
    state.changes = await getJson("/rates/changes");
  } catch (error) {
    document.getElementById("content").hidden = true;
    showStatus(`Could not reach the API: ${error.message}`);
    return;
  }
  if (state.changes.length === 0) {
    document.getElementById("content").hidden = true;
    showStatus("Not enough data yet. Load at least two bulletins: python -m rate_insight.pipeline --days 30");
    return;
  }

  const latestDate = state.changes.map((row) => row.rate_date).sort().at(-1);
  const longDate = formatDate(latestDate, { day: "numeric", month: "long", year: "numeric" });
  document.getElementById("as-of").textContent = `TCMB indicative rates · latest bulletin ${longDate}`;

  const select = document.getElementById("currency");
  const codes = state.changes.map((row) => row.currency_code).sort();
  codes.forEach((code) => select.append(new Option(code, code, false, code === "USD")));

  applyChartTheme();
  renderTiles();
  drawChanges();
  await loadHistory();

  select.addEventListener("change", loadHistory);
  document.getElementById("days").addEventListener("change", loadHistory);

  // Redraw the charts with the other palette when the system switches light/dark.
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    applyChartTheme();
    drawChanges();
    drawHistory();
  });
}

init();