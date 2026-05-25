import os
import base64
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
from datetime import datetime
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding

app = Flask(__name__)
CORS(app)

# ── In-memory entry store (last 500 entries) ──
entry_store = []

# ── Load private key ──
key_path = os.path.join(os.path.dirname(__file__), '..', 'keys_decoding', 'private_key.pem')
with open(key_path, "rb") as f:
    private_key = serialization.load_pem_private_key(f.read(), password=None)

def decrypt_entry_field(encrypted_b64):
    if not encrypted_b64:
        return ""
    try:
        ciphertext = base64.b64decode(encrypted_b64)
        plaintext = private_key.decrypt(
            ciphertext,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
        )
        return plaintext.decode('utf-8')
    except Exception as e:
        return f"[FAILED: {e}]"

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>INTERCEPT // DASHBOARD</title>
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=VT323&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
  :root {
    --green: #00ff41;
    --green-dim: #00c032;
    --green-dark: #003d0f;
    --green-glow: rgba(0,255,65,0.15);
    --amber: #ffb300;
    --red: #ff3131;
    --blue: #00cfff;
    --bg: #060a06;
    --surface: #0b0f0b;
    --surface2: #111711;
    --border: rgba(0,255,65,0.25);
    --border-bright: rgba(0,255,65,0.6);
    --text-dim: #4a7a4a;
    --text-mid: #7bc47b;
  }

  * { margin: 0; padding: 0; box-sizing: border-box; }

  body {
    background: var(--bg);
    color: var(--green);
    font-family: 'Share Tech Mono', monospace;
    font-size: 13px;
    min-height: 100vh;
    overflow-x: hidden;
  }

  body::before {
    content: '';
    position: fixed;
    inset: 0;
    background: repeating-linear-gradient(
      0deg,
      transparent,
      transparent 2px,
      rgba(0,0,0,0.08) 2px,
      rgba(0,0,0,0.08) 4px
    );
    pointer-events: none;
    z-index: 9999;
  }

  /* ── HEADER ── */
  .header {
    border-bottom: 1px solid var(--border);
    padding: 14px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--surface);
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 18px;
  }

  .logo {
    font-family: 'VT323', monospace;
    font-size: 28px;
    color: var(--green);
    letter-spacing: 4px;
    text-shadow: 0 0 12px var(--green);
    line-height: 1;
  }

  .logo span { color: var(--text-dim); }

  .status-pill {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    color: var(--text-mid);
    border: 1px solid var(--border);
    padding: 4px 10px;
    border-radius: 2px;
  }

  .status-dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--green);
    box-shadow: 0 0 6px var(--green);
    animation: pulse 2s infinite;
  }

  .status-dot.offline { background: var(--red); box-shadow: 0 0 6px var(--red); animation: none; }

  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 16px;
    font-size: 11px;
    color: var(--text-dim);
  }

  #clock { color: var(--text-mid); letter-spacing: 2px; }

  .demo-toggle {
    background: transparent;
    border: 1px solid var(--border-bright);
    color: var(--green);
    font-family: 'Share Tech Mono', monospace;
    font-size: 11px;
    padding: 4px 12px;
    cursor: pointer;
    letter-spacing: 1px;
    transition: background 0.15s;
  }

  .demo-toggle:hover { background: var(--green-glow); }
  .demo-toggle.active { background: var(--green-dark); border-color: var(--green); }

  /* ── SUB-HEADER ── */
  .sub-header {
    padding: 6px 24px;
    background: var(--bg);
    border-bottom: 1px solid var(--border);
    font-size: 11px;
    color: var(--text-dim);
    letter-spacing: 1px;
    display: flex;
    gap: 24px;
  }

  .sub-header span { color: var(--text-mid); }

  /* ── METRICS ROW ── */
  .metrics {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1px;
    border-bottom: 1px solid var(--border);
    background: var(--border);
  }

  .metric-card {
    background: var(--surface);
    padding: 16px 20px;
    position: relative;
    overflow: hidden;
  }

  .metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--green), transparent);
    opacity: 0.4;
  }

  .metric-card.danger::before { background: linear-gradient(90deg, transparent, var(--red), transparent); }
  .metric-card.warn::before { background: linear-gradient(90deg, transparent, var(--amber), transparent); }
  .metric-card.info::before { background: linear-gradient(90deg, transparent, var(--blue), transparent); }

  .metric-label {
    font-size: 10px;
    color: var(--text-dim);
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 8px;
  }

  .metric-value {
    font-family: 'VT323', monospace;
    font-size: 42px;
    line-height: 1;
    color: var(--green);
    text-shadow: 0 0 16px rgba(0,255,65,0.5);
  }

  .metric-card.danger .metric-value { color: var(--red); text-shadow: 0 0 16px rgba(255,49,49,0.5); }
  .metric-card.warn .metric-value { color: var(--amber); text-shadow: 0 0 16px rgba(255,179,0,0.5); }
  .metric-card.info .metric-value { color: var(--blue); text-shadow: 0 0 16px rgba(0,207,255,0.5); }

  .metric-sub {
    font-size: 10px;
    color: var(--text-dim);
    margin-top: 4px;
  }

  .metric-delta { color: var(--green-dim); }
  .metric-delta.neg { color: var(--red); }

  /* ── MAIN GRID ── */
  .main-grid {
    display: grid;
    grid-template-columns: 1fr 380px;
    gap: 1px;
    background: var(--border);
    flex: 1;
  }

  .panel {
    background: var(--surface);
    display: flex;
    flex-direction: column;
  }

  .panel-header {
    padding: 10px 16px;
    border-bottom: 1px solid var(--border);
    font-size: 11px;
    letter-spacing: 2px;
    color: var(--text-mid);
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--surface2);
  }

  .panel-header-tag {
    font-size: 10px;
    color: var(--text-dim);
    border: 1px solid var(--border);
    padding: 1px 6px;
    border-radius: 1px;
  }

  /* ── LOG FEED ── */
  .log-feed {
    flex: 1;
    overflow-y: auto;
    padding: 8px 0;
    max-height: calc(100vh - 280px);
    min-height: 300px;
  }

  .log-feed::-webkit-scrollbar { width: 4px; }
  .log-feed::-webkit-scrollbar-track { background: var(--bg); }
  .log-feed::-webkit-scrollbar-thumb { background: var(--green-dark); border-radius: 2px; }

  .log-entry {
    padding: 8px 16px;
    border-bottom: 1px solid rgba(0,255,65,0.07);
    cursor: pointer;
    transition: background 0.1s;
    position: relative;
  }

  .log-entry:hover { background: rgba(0,255,65,0.04); }

  .log-entry.selected { background: rgba(0,255,65,0.08); border-left: 2px solid var(--green); }
  .log-entry.risk-high { border-left: 2px solid var(--red); }
  .log-entry.risk-medium { border-left: 2px solid var(--amber); }
  .log-entry.risk-low { border-left: 2px solid var(--green-dim); }
  .log-entry.new-entry { animation: flashIn 0.4s ease; }

  @keyframes flashIn {
    0% { background: rgba(0,255,65,0.2); }
    100% { background: transparent; }
  }

  .log-row1 {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 4px;
  }

  .log-id { color: var(--text-dim); font-size: 11px; min-width: 32px; }
  .log-time { color: var(--text-dim); font-size: 11px; }
  .log-device { color: var(--blue); font-size: 11px; }

  .risk-badge {
    font-size: 10px;
    padding: 1px 6px;
    border-radius: 1px;
    font-weight: bold;
    letter-spacing: 1px;
    margin-left: auto;
  }

  .risk-badge.HIGH { background: rgba(255,49,49,0.2); color: var(--red); border: 1px solid rgba(255,49,49,0.4); }
  .risk-badge.MEDIUM { background: rgba(255,179,0,0.15); color: var(--amber); border: 1px solid rgba(255,179,0,0.4); }
  .risk-badge.LOW { background: rgba(0,192,50,0.1); color: var(--green-dim); border: 1px solid rgba(0,192,50,0.3); }

  .log-content {
    font-size: 12px;
    color: var(--text-mid);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 100%;
  }

  .log-row3 {
    display: flex;
    gap: 12px;
    margin-top: 3px;
  }

  .log-meta { font-size: 10px; color: var(--text-dim); }
  .log-meta span { color: var(--text-mid); }

  /* ── DETAIL PANEL ── */
  .detail-panel {
    padding: 14px 16px;
    flex: 1;
    overflow-y: auto;
    max-height: calc(100vh - 280px);
    min-height: 300px;
  }

  .detail-panel::-webkit-scrollbar { width: 4px; }
  .detail-panel::-webkit-scrollbar-track { background: var(--bg); }
  .detail-panel::-webkit-scrollbar-thumb { background: var(--green-dark); }

  .detail-placeholder {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: var(--text-dim);
    font-size: 11px;
    letter-spacing: 2px;
    gap: 8px;
    min-height: 200px;
  }

  .detail-placeholder .cursor {
    display: inline-block;
    width: 10px; height: 18px;
    background: var(--green-dark);
    animation: blink 1s step-end infinite;
  }

  @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }

  .detail-field {
    margin-bottom: 14px;
  }

  .detail-key {
    font-size: 10px;
    color: var(--text-dim);
    letter-spacing: 2px;
    margin-bottom: 4px;
    text-transform: uppercase;
  }

  .detail-val {
    font-size: 13px;
    color: var(--green);
    word-break: break-all;
    line-height: 1.5;
  }

  .detail-val.content-val {
    background: var(--bg);
    border: 1px solid var(--border);
    padding: 10px 12px;
    font-size: 12px;
    color: var(--text-mid);
    line-height: 1.7;
    white-space: pre-wrap;
    word-break: break-word;
  }

  .conf-bar-wrap { margin-top: 6px; }
  .conf-bar-bg { background: var(--bg); height: 6px; border-radius: 1px; overflow: hidden; border: 1px solid var(--border); }
  .conf-bar-fill { height: 100%; background: var(--green); box-shadow: 0 0 6px var(--green); transition: width 0.4s; }

  /* ── BOTTOM CHARTS ── */
  .charts-row {
    display: grid;
    grid-template-columns: 1fr 1fr 380px;
    gap: 1px;
    background: var(--border);
    border-top: 1px solid var(--border);
  }

  .chart-panel {
    background: var(--surface);
    padding: 14px 16px;
    position: relative;
  }

  .chart-panel canvas { max-height: 160px; }

  .mini-list { list-style: none; margin-top: 10px; }
  .mini-list li {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 5px 0;
    border-bottom: 1px solid rgba(0,255,65,0.07);
    font-size: 12px;
    color: var(--text-mid);
  }

  .mini-list li:last-child { border-bottom: none; }
  .mini-list .ml-label { display: flex; align-items: center; gap: 8px; }
  .ml-dot { width: 8px; height: 8px; border-radius: 50%; }
  .mini-list .ml-count { color: var(--green); font-family: 'VT323', monospace; font-size: 18px; }

  .timeline-bar { display: flex; align-items: flex-end; gap: 2px; height: 100px; margin-top: 10px; padding-top: 10px; }
  .tbar {
    flex: 1;
    background: rgba(0,255,65,0.1);
    border: 1px solid var(--border);
    border-radius: 1px;
    position: relative;
    transition: height 0.3s;
    min-height: 4px;
  }
  .tbar:hover { background: rgba(0,255,65,0.25); }
  .tbar-label { font-size: 9px; color: var(--text-dim); text-align: center; margin-top: 4px; }

  /* ── SCROLLBAR ── */
  * { scrollbar-width: thin; scrollbar-color: var(--green-dark) var(--bg); }

</style>
</head>
<body>

<!-- HEADER -->
<div class="header">
  <div class="header-left">
    <div class="logo">INTERCEPT<span>//</span>DASH</div>
    <div class="status-pill">
      <div class="status-dot" id="status-dot"></div>
      <span id="status-text">DEMO MODE</span>
    </div>
  </div>
  <div class="header-right">
    <button class="demo-toggle active" id="demo-btn" onclick="toggleDemo()">[ DEMO ]</button>
    <div id="clock">00:00:00</div>
  </div>
</div>

<!-- SUB-HEADER -->
<div class="sub-header">
  SRC: <span id="src-addr">/sync</span>
  &nbsp;·&nbsp; PROTO: <span>HTTP</span>
  &nbsp;·&nbsp; ENC: <span>RSA</span>
  &nbsp;·&nbsp; SESSION: <span id="session-id">—</span>
  &nbsp;·&nbsp; LAST SYNC: <span id="last-sync">—</span>
</div>

<!-- METRICS -->
<div class="metrics">
  <div class="metric-card">
    <div class="metric-label">// TOTAL INTERCEPTED</div>
    <div class="metric-value" id="m-total">0</div>
    <div class="metric-sub">entries decrypted</div>
  </div>
  <div class="metric-card danger">
    <div class="metric-label">// HIGH RISK</div>
    <div class="metric-value" id="m-high">0</div>
    <div class="metric-sub metric-delta neg" id="m-high-pct">0% of total</div>
  </div>
  <div class="metric-card warn">
    <div class="metric-label">// AVG CONFIDENCE</div>
    <div class="metric-value" id="m-conf">0%</div>
    <div class="metric-sub">classification accuracy</div>
  </div>
  <div class="metric-card info">
    <div class="metric-label">// ACTIVE DEVICES</div>
    <div class="metric-value" id="m-devices">0</div>
    <div class="metric-sub" id="m-device-ids">no devices</div>
  </div>
</div>

<!-- MAIN CONTENT -->
<div class="main-grid">
  <!-- LOG FEED -->
  <div class="panel">
    <div class="panel-header">
      // LIVE ENTRY FEED
      <div class="panel-header-tag" id="entry-count">0 ENTRIES</div>
    </div>
    <div class="log-feed" id="log-feed">
      <div style="padding:40px;text-align:center;color:var(--text-dim);letter-spacing:2px;font-size:11px;">
        AWAITING DATA...<br><br>
        <span style="font-size:10px;">Start demo or connect to Flask server</span>
      </div>
    </div>
  </div>

  <!-- DETAIL PANEL -->
  <div class="panel">
    <div class="panel-header">
      // ENTRY DETAIL
      <div class="panel-header-tag" id="selected-id">NONE</div>
    </div>
    <div class="detail-panel" id="detail-panel">
      <div class="detail-placeholder">
        <div class="cursor"></div>
        SELECT AN ENTRY
      </div>
    </div>
  </div>
</div>

<!-- BOTTOM CHARTS -->
<div class="charts-row">
  <!-- Risk Distribution -->
  <div class="chart-panel">
    <div class="panel-header" style="margin:-14px -16px 10px -16px;padding:8px 16px">// RISK DISTRIBUTION</div>
    <canvas id="chart-risk"></canvas>
  </div>

  <!-- Type Distribution -->
  <div class="chart-panel">
    <div class="panel-header" style="margin:-14px -16px 10px -16px;padding:8px 16px">// ENTRY TYPES</div>
    <ul class="mini-list" id="type-list">
      <li style="color:var(--text-dim);font-size:11px;letter-spacing:2px">NO DATA YET</li>
    </ul>
  </div>

  <!-- Activity Timeline -->
  <div class="chart-panel">
    <div class="panel-header" style="margin:-14px -16px 10px -16px;padding:8px 16px">// ACTIVITY TIMELINE (24H)</div>
    <div class="timeline-bar" id="timeline"></div>
    <div style="display:flex;justify-content:space-between;font-size:9px;color:var(--text-dim);margin-top:4px" id="timeline-labels"></div>
  </div>
</div>

<script>
// ── STATE ──
let allEntries = [];
let selectedId = null;
let isDemoMode = true;
let demoInterval = null;
let syncInterval = null;
let riskChart = null;

const TYPE_COLORS = {
  'SMS': '#00ff41',
  'EMAIL': '#00cfff',
  'CALL_LOG': '#ffb300',
  'CLIPBOARD': '#ff6b35',
  'NOTIFICATION': '#b280ff',
  'CONTACT': '#7bc47b',
  'BROWSER': '#ff3131',
  'DEFAULT': '#4a7a4a'
};

// ── DEMO DATA ──
const DEMO_TYPES = ['SMS', 'EMAIL', 'CALL_LOG', 'CLIPBOARD', 'NOTIFICATION', 'CONTACT', 'BROWSER'];
const DEMO_RISKS = ['LOW', 'LOW', 'LOW', 'MEDIUM', 'MEDIUM', 'HIGH'];
const DEMO_DEVICES = ['a3f91b', 'c72e4d', 'b18a2c'];
const DEMO_CONTENTS = [
  'hey are you coming tonight? dinner reservation at 8',
  'Your OTP is 847291. Valid for 10 minutes. Do not share.',
  'Re: Q3 financial projections — see attached spreadsheet',
  'Incoming call from +1-555-0127 duration: 4m 32s',
  'Password reset link: https://accounts.example.com/reset?token=xK9p...',
  'Bitcoin wallet backup phrase: word1 word2 word3 word4...',
  'Meeting at 3pm confirmed. Location: 1st floor conf room B',
  'Your bank statement is ready. Balance: $12,847.33',
  'New login detected from IP 185.220.101.x — Romania',
  'Credit card ending 4821 — transaction declined: $3,200.00',
];

let demoIdCounter = 1;

function genDemoEntry() {
  const type = DEMO_TYPES[Math.floor(Math.random() * DEMO_TYPES.length)];
  const risk = DEMO_RISKS[Math.floor(Math.random() * DEMO_RISKS.length)];
  const content = DEMO_CONTENTS[Math.floor(Math.random() * DEMO_CONTENTS.length)];
  const device = DEMO_DEVICES[Math.floor(Math.random() * DEMO_DEVICES.length)];
  return {
    id: demoIdCounter++,
    deviceId: device,
    timestamp: Date.now() - Math.floor(Math.random() * 3600000),
    length: content.length + Math.floor(Math.random() * 200),
    confidence: 0.72 + Math.random() * 0.27,
    type: type,
    riskLevel: risk,
    content: content,
  };
}

// ── CLOCK ──
function updateClock() {
  const now = new Date();
  document.getElementById('clock').textContent =
    now.toTimeString().slice(0, 8);
}
setInterval(updateClock, 1000);
updateClock();

// ── SESSION ID ──
document.getElementById('session-id').textContent =
  Math.random().toString(16).slice(2, 10).toUpperCase();

// ── TOGGLE DEMO ──
function toggleDemo() {
  isDemoMode = !isDemoMode;
  const btn = document.getElementById('demo-btn');
  btn.textContent = isDemoMode ? '[ DEMO ]' : '[ LIVE ]';
  btn.classList.toggle('active', isDemoMode);

  if (isDemoMode) {
    startDemo();
    if (syncInterval) { clearInterval(syncInterval); syncInterval = null; }
  } else {
    stopDemo();
    startLiveSync();
  }
}

function startDemo() {
  setStatus(true, 'DEMO MODE');
  // Feed in a batch first
  for (let i = 0; i < 12; i++) {
    const e = genDemoEntry();
    e.timestamp = Date.now() - (12 - i) * 18000;
    allEntries.push(e);
  }
  renderAll();

  demoInterval = setInterval(() => {
    if (Math.random() < 0.7) {
      const e = genDemoEntry();
      allEntries.unshift(e);
      if (allEntries.length > 200) allEntries.pop();
      renderAll();
      flashNewEntry(e.id);
    }
  }, 2000);
}

function stopDemo() {
  if (demoInterval) { clearInterval(demoInterval); demoInterval = null; }
}

// ── LIVE SYNC ──
function startLiveSync() {
  setStatus(false, 'CONNECTING...');
  fetchEntries();
  syncInterval = setInterval(fetchEntries, 3000);
}

async function fetchEntries() {
  try {
    const res = await fetch('/entries');
    if (!res.ok) throw new Error('bad response');
    const data = await res.json();
    const prevLen = allEntries.length;
    allEntries = data.reverse();
    setStatus(true, 'LIVE — SYNCED');
    document.getElementById('last-sync').textContent = new Date().toTimeString().slice(0,8);
    renderAll();
    if (allEntries.length > prevLen) flashNewEntry(allEntries[0].id);
  } catch (e) {
    setStatus(false, 'CONN FAILED');
  }
}

function setStatus(online, text) {
  const dot = document.getElementById('status-dot');
  const label = document.getElementById('status-text');
  dot.className = 'status-dot' + (online ? '' : ' offline');
  label.textContent = text;
}

// ── RENDER ──
function renderAll() {
  updateMetrics();
  renderFeed();
  renderCharts();
  renderTimeline();
  renderTypeList();
  document.getElementById('last-sync').textContent = new Date().toTimeString().slice(0,8);
}

function updateMetrics() {
  const total = allEntries.length;
  const highRisk = allEntries.filter(e => e.riskLevel === 'HIGH').length;
  const avgConf = total ? allEntries.reduce((a, e) => a + e.confidence, 0) / total : 0;
  const devices = [...new Set(allEntries.map(e => e.deviceId))];

  animCount('m-total', total);
  animCount('m-high', highRisk);
  document.getElementById('m-high-pct').textContent =
    total ? (highRisk / total * 100).toFixed(0) + '% of total' : '0% of total';
  document.getElementById('m-conf').textContent = (avgConf * 100).toFixed(0) + '%';
  document.getElementById('m-devices').textContent = devices.length;
  document.getElementById('m-device-ids').textContent =
    devices.slice(0, 3).map(d => '#' + d.slice(0, 6)).join(' ') || 'no devices';
  document.getElementById('entry-count').textContent = total + ' ENTRIES';
}

function animCount(id, target) {
  const el = document.getElementById(id);
  const current = parseInt(el.textContent) || 0;
  if (current === target) return;
  const step = Math.ceil(Math.abs(target - current) / 10);
  const timer = setInterval(() => {
    const now = parseInt(el.textContent) || 0;
    if (Math.abs(now - target) <= step) {
      el.textContent = target;
      clearInterval(timer);
    } else {
      el.textContent = now + (target > now ? step : -step);
    }
  }, 30);
}

function renderFeed() {
  const feed = document.getElementById('log-feed');
  const sorted = [...allEntries].sort((a, b) => b.timestamp - a.timestamp);

  if (sorted.length === 0) {
    feed.innerHTML = `<div style="padding:40px;text-align:center;color:var(--text-dim);letter-spacing:2px;font-size:11px;">AWAITING DATA...</div>`;
    return;
  }

  feed.innerHTML = sorted.map(e => {
    const dt = new Date(e.timestamp);
    const timeStr = dt.toTimeString().slice(0, 8);
    const dateStr = dt.toLocaleDateString('en-US', { month: '2-digit', day: '2-digit' });
    const isSelected = e.id === selectedId;
    return `
      <div class="log-entry risk-${e.riskLevel.toLowerCase()} ${isSelected ? 'selected' : ''}" id="entry-${e.id}" onclick="selectEntry(${e.id})">
        <div class="log-row1">
          <span class="log-id">#${String(e.id).padStart(3,'0')}</span>
          <span class="log-time">${dateStr} ${timeStr}</span>
          <span class="log-device">DEV:${e.deviceId.slice(0,6)}</span>
          <span class="risk-badge ${e.riskLevel}">${e.riskLevel}</span>
        </div>
        <div class="log-content">${escHtml(e.content)}</div>
        <div class="log-row3">
          <span class="log-meta">TYPE: <span>${e.type}</span></span>
          <span class="log-meta">LEN: <span>${e.length}</span></span>
          <span class="log-meta">CONF: <span>${(e.confidence * 100).toFixed(0)}%</span></span>
        </div>
      </div>`;
  }).join('');
}

function flashNewEntry(id) {
  setTimeout(() => {
    const el = document.getElementById('entry-' + id);
    if (el) el.classList.add('new-entry');
  }, 50);
}

function selectEntry(id) {
  selectedId = id;
  renderFeed();

  const entry = allEntries.find(e => e.id === id);
  if (!entry) return;

  document.getElementById('selected-id').textContent = '#' + String(id).padStart(3, '0');

  const dt = new Date(entry.timestamp);
  const conf = (entry.confidence * 100).toFixed(1);
  const barW = Math.round(entry.confidence * 100);

  document.getElementById('detail-panel').innerHTML = `
    <div class="detail-field">
      <div class="detail-key">ENTRY ID</div>
      <div class="detail-val">#${String(entry.id).padStart(3,'0')}</div>
    </div>
    <div class="detail-field">
      <div class="detail-key">DEVICE ID</div>
      <div class="detail-val" style="color:var(--blue)">${entry.deviceId}</div>
    </div>
    <div class="detail-field">
      <div class="detail-key">TIMESTAMP</div>
      <div class="detail-val">${dt.toISOString().replace('T', ' ').slice(0, 19)}</div>
    </div>
    <div class="detail-field">
      <div class="detail-key">TYPE</div>
      <div class="detail-val" style="color:${TYPE_COLORS[entry.type] || TYPE_COLORS.DEFAULT}">${entry.type}</div>
    </div>
    <div class="detail-field">
      <div class="detail-key">RISK LEVEL</div>
      <div class="detail-val">
        <span class="risk-badge ${entry.riskLevel}" style="font-size:13px">${entry.riskLevel}</span>
      </div>
    </div>
    <div class="detail-field">
      <div class="detail-key">CONFIDENCE — ${conf}%</div>
      <div class="conf-bar-wrap">
        <div class="conf-bar-bg"><div class="conf-bar-fill" style="width:${barW}%"></div></div>
      </div>
    </div>
    <div class="detail-field">
      <div class="detail-key">CHAR LENGTH</div>
      <div class="detail-val">${entry.length}</div>
    </div>
    <div class="detail-field">
      <div class="detail-key">DECRYPTED CONTENT</div>
      <div class="detail-val content-val">${escHtml(entry.content)}</div>
    </div>
  `;
}

// ── CHARTS ──
function renderCharts() {
  const high = allEntries.filter(e => e.riskLevel === 'HIGH').length;
  const med = allEntries.filter(e => e.riskLevel === 'MEDIUM').length;
  const low = allEntries.filter(e => e.riskLevel === 'LOW').length;

  if (riskChart) {
    riskChart.data.datasets[0].data = [high, med, low];
    riskChart.update('none');
    return;
  }

  const ctx = document.getElementById('chart-risk').getContext('2d');
  riskChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['HIGH', 'MEDIUM', 'LOW'],
      datasets: [{
        data: [high, med, low],
        backgroundColor: ['rgba(255,49,49,0.7)', 'rgba(255,179,0,0.7)', 'rgba(0,192,50,0.5)'],
        borderColor: ['#ff3131', '#ffb300', '#00c032'],
        borderWidth: 1,
        hoverOffset: 4,
      }]
    },
    options: {
      cutout: '68%',
      responsive: true,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            color: '#7bc47b',
            font: { family: "'Share Tech Mono', monospace", size: 11 },
            boxWidth: 12,
            padding: 10,
          }
        },
        tooltip: {
          backgroundColor: '#0b0f0b',
          borderColor: 'rgba(0,255,65,0.3)',
          borderWidth: 1,
          titleColor: '#00ff41',
          bodyColor: '#7bc47b',
          titleFont: { family: "'Share Tech Mono', monospace" },
          bodyFont: { family: "'Share Tech Mono', monospace" },
        }
      }
    }
  });
}

function renderTypeList() {
  const counts = {};
  allEntries.forEach(e => { counts[e.type] = (counts[e.type] || 0) + 1; });
  const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);

  const ul = document.getElementById('type-list');
  if (sorted.length === 0) {
    ul.innerHTML = `<li style="color:var(--text-dim);font-size:11px;letter-spacing:2px">NO DATA YET</li>`;
    return;
  }

  ul.innerHTML = sorted.map(([type, count]) => {
    const color = TYPE_COLORS[type] || TYPE_COLORS.DEFAULT;
    return `<li>
      <span class="ml-label">
        <span class="ml-dot" style="background:${color};box-shadow:0 0 4px ${color}"></span>
        ${type}
      </span>
      <span class="ml-count">${count}</span>
    </li>`;
  }).join('');
}

function renderTimeline() {
  const now = Date.now();
  const hourMs = 3600000;
  const buckets = new Array(12).fill(0);
  allEntries.forEach(e => {
    const ago = now - e.timestamp;
    const bucket = Math.floor(ago / (hourMs * 2));
    if (bucket >= 0 && bucket < 12) buckets[11 - bucket]++;
  });

  const max = Math.max(...buckets, 1);
  const container = document.getElementById('timeline');
  const labels = document.getElementById('timeline-labels');

  container.innerHTML = buckets.map((v, i) => {
    const pct = Math.round((v / max) * 90);
    return `<div class="tbar" style="height:${pct + 4}%" title="${v} entries"></div>`;
  }).join('');

  const labelArr = [];
  for (let i = 11; i >= 0; i--) {
    const h = new Date(now - i * 2 * hourMs);
    labelArr.push(`${String(h.getHours()).padStart(2,'0')}h`);
  }
  labels.innerHTML = [0,3,6,9,11].map(i => `<span>${labelArr[i]}</span>`).join('');
}

// ── UTILS ──
function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ── BOOT ──
// Start in live mode when served from Flask
isDemoMode = false;
const btn = document.getElementById('demo-btn');
btn.textContent = '[ LIVE ]';
btn.classList.remove('active');
startLiveSync();
</script>
</body>
</html>
"""

@app.route('/dashboard')
def dashboard():
    return render_template_string(DASHBOARD_HTML)

@app.route('/entries', methods=['GET'])
def get_entries():
    return jsonify(entry_store), 200

@app.route('/sync', methods=['POST'])
def sync_data():
    entries = request.json

    print(f"\n--- Received Sync Request at {datetime.now()} ---")
    print(f"Total Entries: {len(entries)}")

    for entry in entries:
        readable_date = datetime.fromtimestamp(entry['timestamp'] / 1000.0)

        decrypted_type    = decrypt_entry_field(entry.get('type'))
        decrypted_risk    = decrypt_entry_field(entry.get('riskLevel'))
        decrypted_content = decrypt_entry_field(entry.get('content'))

        # Store decoded entry for the dashboard
        entry_store.append({
            "id":         entry['id'],
            "deviceId":   entry['deviceId'],
            "timestamp":  entry['timestamp'],
            "length":     entry['length'],
            "confidence": entry['confidence'],
            "type":       decrypted_type,
            "riskLevel":  decrypted_risk,
            "content":    decrypted_content,
        })

        # Keep only the last 500 entries
        if len(entry_store) > 500:
            entry_store.pop(0)

        print("\n-------------------------------------------")
        print(f"ID:         {entry['id']}")
        print(f"Device:     {entry['deviceId']}")
        print(f"Time:       {readable_date}")
        print(f"Length:     {entry['length']} chars")
        print(f"Confidence: {entry['confidence'] * 100}%")
        print(f"Type:       {decrypted_type} (Decrypted)")
        print(f"Risk:       {decrypted_risk} (Decrypted)")
        print(f"Content:    {decrypted_content}")
        print("-------------------------------------------")

    return jsonify({
        "status": "success",
        "message": f"Successfully received {len(entries)} entries"
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)