"""KRICHVORA — Phase 2 Enterprise Platform Console HTML/CSS/JS.

Adheres strictly to the Phase 1 brand identity:
  - Deep black / charcoal foundation (#07080c, #0e1017, #131620)
  - Metallic silver geometric K symbol and KRICHVORA wordmark
  - Selective violet orbital accent (#8b5cf6 / #7c3aed)
  - Clean, high-contrast neutral typography (Inter)
  - No star element, no removed tagline, no registered symbol
"""

INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>KRICHVORA — AI Workforce Platform</title>
  <meta name="description" content="Turn complex work into coordinated intelligent execution. KRICHVORA coordinates intelligent agents, models, business context, and authorized tools with human oversight." />
  <link rel="icon" type="image/svg+xml" href="/brand/krichvora-mark-dark.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #07080c;
      --bg-elevated: #0e1017;
      --bg-surface: #131620;
      --bg-input: #0a0c12;
      --border: rgba(226, 232, 240, 0.11);
      --border-strong: rgba(226, 232, 240, 0.22);
      --silver-light: #f8fafc;
      --silver-mid: #cbd5e1;
      --silver-dark: #94a3b8;
      --violet: #8b5cf6;
      --violet-strong: #7c3aed;
      --violet-text: #c4b5fd;
      --violet-soft: rgba(139, 92, 246, 0.13);
      --violet-border: rgba(167, 139, 250, 0.36);
      --text: #f4f4f6;
      --text-secondary: #cbd5e1;
      --text-muted: #94a3b8;
      --ok: #4ade80;
      --ok-bg: rgba(22, 163, 74, 0.13);
      --ok-border: rgba(74, 222, 128, 0.3);
      --warn: #fbbf24;
      --warn-bg: rgba(217, 119, 6, 0.13);
      --warn-border: rgba(251, 191, 36, 0.34);
      --err: #f87171;
      --err-bg: rgba(220, 38, 38, 0.13);
      --err-border: rgba(248, 113, 113, 0.34);
      --radius-lg: 14px;
      --radius-md: 9px;
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; color-scheme: dark; }
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: var(--bg); }
    ::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, 0.26); border-radius: 9999px; }

    body {
      margin: 0; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      color: var(--text); background: var(--bg); line-height: 1.5; -webkit-font-smoothing: antialiased;
    }

    .wordmark-text {
      font-weight: 600; letter-spacing: 0.2em; text-transform: uppercase; line-height: 1;
      background: linear-gradient(180deg, var(--silver-light) 0%, var(--silver-mid) 52%, var(--silver-dark) 100%);
      -webkit-background-clip: text; background-clip: text; color: transparent;
    }

    /* App Shell Top Bar */
    .topbar {
      position: sticky; top: 0; z-index: 50;
      background: rgba(7, 8, 12, 0.88); backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
    }
    .topbar-inner {
      max-width: 1360px; margin: 0 auto; padding: 12px 24px;
      display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
    }
    .brand-link { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; }
    .brand-link .wordmark-text { font-size: 15px; }
    .ws-controls { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .ws-select {
      background: var(--bg-surface); color: var(--text); border: 1px solid var(--border-strong);
      border-radius: 8px; padding: 7px 10px; font-size: 12.5px; font-family: inherit; max-width: 240px;
    }

    /* View Navigation Strip */
    .view-nav {
      border-top: 1px solid var(--border); background: var(--bg-elevated);
    }
    .view-nav-inner {
      max-width: 1360px; margin: 0 auto; padding: 0 24px;
      display: flex; gap: 4px; overflow-x: auto;
    }
    .vtab {
      border: none; background: transparent; color: var(--text-muted); font-family: inherit;
      font-size: 13px; font-weight: 500; padding: 12px 14px; cursor: pointer; white-space: nowrap;
      border-bottom: 2px solid transparent; transition: color 0.16s, border-color 0.16s;
    }
    .vtab:hover { color: var(--text); }
    .vtab.active { color: var(--silver-light); border-bottom-color: var(--violet); }

    /* Main Layout */
    main { max-width: 1360px; margin: 0 auto; padding: 28px 24px 64px; }
    .view { display: none; }
    .view.active { display: block; }

    /* Buttons & Badges */
    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      border-radius: 8px; font-family: inherit; font-weight: 500; font-size: 13px;
      border: 1px solid transparent; cursor: pointer; text-decoration: none; white-space: nowrap;
      padding: 8px 15px; transition: background-color 0.15s, border-color 0.15s;
    }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .btn-primary { background: var(--silver-light); color: #07080c; }
    .btn-primary:hover:not(:disabled) { background: #e2e8f0; }
    .btn-accent { background: var(--violet-strong); color: #fff; }
    .btn-accent:hover:not(:disabled) { background: var(--violet); }
    .btn-outline { background: transparent; color: var(--text); border-color: var(--border-strong); }
    .btn-outline:hover:not(:disabled) { background: rgba(255,255,255,0.05); }
    .btn-danger { background: var(--err-bg); color: var(--err); border-color: var(--err-border); }
    .btn-sm { padding: 6px 11px; font-size: 12px; }

    .badge {
      display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px;
      border-radius: 9999px; font-size: 11px; font-weight: 500;
      background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary);
    }
    .badge.ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .badge.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .badge.violet { background: var(--violet-soft); border-color: var(--violet-border); color: var(--violet-text); }
    .badge.err { background: var(--err-bg); border-color: var(--err-border); color: var(--err); }
    .dot { width: 6px; height: 6px; border-radius: 9999px; background: currentColor; }

    /* Cards & Grids */
    .eyebrow { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.13em; color: var(--violet-text); margin-bottom: 6px; }
    .page-title { font-size: 28px; font-weight: 600; letter-spacing: -0.025em; margin: 0 0 6px; color: var(--silver-light); }
    .page-sub { font-size: 14px; color: var(--text-muted); margin: 0 0 22px; max-width: 720px; }

    .card { background: var(--bg-elevated); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 20px 22px; }
    .card h3 { font-size: 16px; font-weight: 600; margin: 0 0 6px; color: var(--silver-light); }
    .card p { margin: 0; font-size: 13px; color: var(--text-muted); line-height: 1.5; }
    .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
    .grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }

    /* Hero Banner inside Overview */
    .hero-banner {
      position: relative; overflow: hidden; border: 1px solid var(--border); border-radius: 18px;
      padding: 40px 36px; margin-bottom: 20px;
      background: radial-gradient(ellipse 65% 65% at 78% 15%, rgba(124, 58, 237, 0.16), transparent 70%), var(--bg-elevated);
    }
    .hero-banner h1 { font-size: 40px; font-weight: 600; letter-spacing: -0.03em; line-height: 1.08; margin: 0 0 12px; max-width: 720px; color: var(--silver-light); }
    .hero-banner p { font-size: 15.5px; color: var(--text-secondary); max-width: 660px; margin: 0 0 22px; line-height: 1.6; }

    /* KPIs */
    .kpi { background: var(--bg-elevated); border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px; }
    .kpi-lbl { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.09em; color: var(--text-muted); }
    .kpi-val { font-size: 28px; font-weight: 600; color: var(--silver-light); margin-top: 6px; letter-spacing: -0.02em; }
    .kpi-sub { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

    /* Forms */
    label.fl { display: block; font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.07em; color: var(--text-muted); margin: 10px 0 5px; }
    input, textarea, select {
      width: 100%; background: var(--bg-input); color: var(--text); border: 1px solid var(--border);
      border-radius: var(--radius-md); padding: 9px 11px; font-family: inherit; font-size: 13.5px;
    }
    input:focus, textarea:focus, select:focus { outline: none; border-color: var(--violet); box-shadow: 0 0 0 3px var(--violet-soft); }
    textarea { min-height: 82px; resize: vertical; }
    .row { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
    .check-row { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 8px; font-size: 12.5px; color: var(--text-secondary); }
    .check-row label { display: inline-flex; align-items: center; gap: 6px; cursor: pointer; }
    .check-row input[type=checkbox] { width: auto; }

    /* Mission Split Layout */
    .split { display: grid; grid-template-columns: 44% 56%; gap: 16px; align-items: start; }
    .lifecycle { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
    .lc-pill { font-size: 11px; padding: 4px 9px; border-radius: 9999px; border: 1px solid var(--border); color: var(--text-muted); background: var(--bg-input); }
    .lc-pill.done { color: var(--ok); border-color: var(--ok-border); background: var(--ok-bg); }
    .lc-pill.paused { color: var(--warn); border-color: var(--warn-border); background: var(--warn-bg); }
    .lc-pill.warn { color: var(--warn); border-color: var(--warn-border); }

    .step-card { background: var(--bg-surface); border: 1px solid var(--border); border-left: 3px solid var(--violet); border-radius: 9px; padding: 10px 12px; margin-bottom: 8px; }
    .step-card.done { border-left-color: var(--ok); }
    .step-card.paused { border-left-color: var(--warn); background: var(--warn-bg); }
    .step-card.error { border-left-color: var(--err); background: var(--err-bg); }
    .step-head { display: flex; justify-content: space-between; font-size: 12.5px; font-weight: 600; color: var(--text); }
    .step-body { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-secondary); white-space: pre-wrap; margin-top: 4px; }

    .approval-box { display: none; border: 1px solid var(--warn-border); background: var(--warn-bg); border-radius: 12px; padding: 14px 16px; margin-bottom: 14px; }
    .approval-box.visible { display: block; }
    .output-box { background: var(--bg-input); border: 1px solid var(--border); border-radius: 10px; padding: 16px; min-height: 220px; max-height: 460px; overflow-y: auto; font-size: 14px; line-height: 1.65; color: var(--text-secondary); white-space: pre-wrap; }
    .output-box h1, .output-box h2, .output-box h3 { color: var(--silver-light); margin: 14px 0 6px; }
    .output-box code { background: var(--bg-surface); padding: 1px 5px; border-radius: 4px; }

    /* Tables / Lists */
    .list-item {
      display: flex; justify-content: space-between; align-items: flex-start; gap: 12px;
      padding: 12px 14px; border: 1px solid var(--border); border-radius: 10px; background: var(--bg-surface); margin-bottom: 8px;
    }
    .list-item strong { font-size: 13.5px; color: var(--silver-light); display: block; }
    .list-item .meta { font-size: 11.5px; color: var(--text-muted); margin-top: 2px; }

    .toast {
      position: fixed; bottom: 20px; right: 20px; z-index: 90;
      background: var(--bg-surface); border: 1px solid var(--violet-border); color: var(--text);
      padding: 11px 16px; border-radius: 10px; font-size: 13px; display: none;
      box-shadow: 0 12px 30px rgba(0,0,0,0.6);
    }
    .toast.show { display: block; }

    /* Modal for Auth / New Workspace */
    .modal-bg { position: fixed; inset: 0; background: rgba(0,0,0,0.7); z-index: 80; display: none; align-items: center; justify-content: center; padding: 20px; }
    .modal-bg.open { display: flex; }
    .modal { width: 100%; max-width: 440px; background: var(--bg-elevated); border: 1px solid var(--border-strong); border-radius: 16px; padding: 24px; }

    /* Footer */
    footer { border-top: 1px solid var(--border); padding: 32px 24px; background: var(--bg-elevated); }
    .footer-inner { max-width: 1360px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--text-muted); }

    @media (max-width: 1024px) {
      .split, .grid-2, .grid-3, .grid-4 { grid-template-columns: 1fr; }
      .hero-banner h1 { font-size: 30px; }
    }
  </style>
</head>
<body>
  <!-- Top Bar -->
  <header class="topbar">
    <div class="topbar-inner">
      <a href="#" class="brand-link" onclick="switchView('overview');return false;">
        <img src="/brand/krichvora-mark-dark.svg" alt="" width="28" height="28" />
        <span class="wordmark-text">KRICHVORA</span>
        <span class="badge violet" style="margin-left:4px;">AI Workforce</span>
      </a>
      <div class="ws-controls">
        <select id="ws-select" class="ws-select" onchange="onSwitchWorkspace()" aria-label="Active workspace"></select>
        <span class="badge" id="role-badge">owner</span>
        <button class="btn btn-outline btn-sm" onclick="openWsModal()">+ Workspace</button>
        <button class="btn btn-outline btn-sm" id="auth-btn" onclick="openAuthModal()">Sign In</button>
      </div>
    </div>
    <nav class="view-nav" aria-label="Platform navigation">
      <div class="view-nav-inner">
        <button class="vtab active" data-view="overview" onclick="switchView('overview')">Overview</button>
        <button class="vtab" data-view="missions" onclick="switchView('missions')">Mission Engine</button>
        <button class="vtab" data-view="studio" onclick="switchView('studio')">Workforce Studio</button>
        <button class="vtab" data-view="agents" onclick="switchView('agents')">Agent Library &amp; Builder</button>
        <button class="vtab" data-view="knowledge" onclick="switchView('knowledge')">Knowledge Base</button>
        <button class="vtab" data-view="control" onclick="switchView('control')">Control Center</button>
        <button class="vtab" data-view="brand" onclick="switchView('brand')">Brand System</button>
      </div>
    </nav>
  </header>

  <main>
    <!-- 1. OVERVIEW -->
    <section class="view active" id="view-overview">
      <div class="hero-banner">
        <div class="eyebrow">AI Workforce Platform · Phase 2 Functional Release</div>
        <h1>Turn complex work into coordinated intelligent execution.</h1>
        <p>
          KRICHVORA coordinates specialized agents, configured models, workspace-isolated knowledge,
          and authorized tools—with output verification, human approval gates, and traceable records.
        </p>
        <div class="row">
          <button class="btn btn-primary" onclick="switchView('missions')">Launch Mission Engine</button>
          <button class="btn btn-outline" onclick="switchView('agents')">Open Agent Builder</button>
          <button class="btn btn-outline" onclick="switchView('control')">Control Center</button>
        </div>
      </div>

      <div class="grid-4" style="margin-bottom:18px;">
        <div class="kpi"><div class="kpi-lbl">Missions Completed</div><div class="kpi-val" id="ov-completed">0</div><div class="kpi-sub" id="ov-awaiting">0 awaiting approval</div></div>
        <div class="kpi"><div class="kpi-lbl">Workspace Knowledge</div><div class="kpi-val" id="ov-docs">0</div><div class="kpi-sub">Strictly isolated per workspace</div></div>
        <div class="kpi"><div class="kpi-lbl">Custom &amp; Library Agents</div><div class="kpi-val" id="ov-agents">6</div><div class="kpi-sub" id="ov-ints">0 integrations active</div></div>
        <div class="kpi"><div class="kpi-lbl">Evaluation Score</div><div class="kpi-val" id="ov-eval">—</div><div class="kpi-sub" id="ov-model">Loading model…</div></div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h3>Quick Mission Launch</h3>
          <p style="margin-bottom:10px;">Run a full 9-stage mission directly inside the active workspace.</p>
          <input id="quick-mission-input" placeholder="e.g., Draft an executive summary of our Operating Handbook priorities with citations" />
          <div class="row" style="margin-top:10px;">
            <button class="btn btn-accent btn-sm" onclick="launchQuickMission()">Start Mission</button>
            <button class="btn btn-outline btn-sm" onclick="switchView('studio')">Open Live Graphs</button>
          </div>
        </div>
        <div class="card">
          <h3>Phase 2 Capabilities Live</h3>
          <div class="row" style="margin-top:10px;">
            <span class="badge ok">FR-01/02 Individual &amp; Business Workspaces</span>
            <span class="badge ok">FR-03–16 Mission Engine</span>
            <span class="badge ok">FR-07/08 Agent Library &amp; Builder</span>
            <span class="badge ok">FR-09/20 Tool Revocation</span>
            <span class="badge ok">FR-10/11 Tenant-Isolated RAG</span>
            <span class="badge ok">FR-17/19 RBAC &amp; Audit Log</span>
            <span class="badge ok">FR-21/22 Usage &amp; Exports</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 2. MISSION ENGINE (9-Stage Lifecycle) -->
    <section class="view" id="view-missions">
      <div class="eyebrow">Central Execution Concept</div>
      <h2 class="page-title">KRICHVORA Mission Engine</h2>
      <p class="page-sub">Submit an objective to run the 9-stage lifecycle: Input → Intent → Plan → Agent/Model → Controlled Execution → Verification → Human Approval → Delivery → Execution Record.</p>

      <div class="lifecycle" id="mission-lifecycle">
        <span class="lc-pill">1 Input</span><span class="lc-pill">2 Intent</span><span class="lc-pill">3 Plan</span>
        <span class="lc-pill">4 Agent &amp; Model</span><span class="lc-pill">5 Execute</span><span class="lc-pill">6 Verify</span>
        <span class="lc-pill">7 Approve</span><span class="lc-pill">8 Deliver</span><span class="lc-pill">9 Record</span>
      </div>

      <div class="split">
        <div class="card">
          <h3>New Mission</h3>
          <label class="fl" for="msn-obj">Objective</label>
          <textarea id="msn-obj" placeholder="Describe the desired business outcome, constraints, and requirements...">Summarize our KRICHVORA Operating Handbook approval policy and quarterly priorities as an executive brief with citations.</textarea>
          <div class="grid-2">
            <div>
              <label class="fl" for="msn-type">Deliverable Format</label>
              <select id="msn-type">
                <option value="report">Executive Report</option>
                <option value="brief">Concise Brief</option>
                <option value="email draft">Email Draft</option>
                <option value="action plan">Action Plan</option>
                <option value="checklist">Checklist</option>
              </select>
            </div>
            <div>
              <label class="fl" for="msn-agent">Agent Selection</label>
              <select id="msn-agent"><option value="auto">Auto Coordinator</option></select>
            </div>
          </div>
          <div class="check-row">
            <label><input type="checkbox" id="msn-approval" /> Require human approval before delivery</label>
          </div>
          <div class="row" style="margin-top:14px;">
            <button class="btn btn-accent" id="msn-run-btn" onclick="runMission()">Execute Mission</button>
            <span class="badge" id="msn-status">Idle</span>
          </div>

          <h3 style="margin-top:22px;">Execution Trace</h3>
          <div id="msn-steps" style="margin-top:10px;"><p>Submit a mission to inspect every stage live.</p></div>
        </div>

        <div>
          <div class="card" style="margin-bottom:16px;">
            <div class="row" style="justify-content:space-between;margin-bottom:10px;">
              <h3 style="margin:0;">Deliverable &amp; Verification</h3>
              <div class="row" id="msn-exports" style="display:none;">
                <a class="btn btn-outline btn-sm" id="exp-md" target="_blank">Export .md</a>
                <a class="btn btn-outline btn-sm" id="exp-txt" target="_blank">Export .txt</a>
                <a class="btn btn-outline btn-sm" id="exp-json" target="_blank">Export .json</a>
              </div>
            </div>

            <div class="approval-box" id="msn-approval-box">
              <strong style="font-size:12px;color:var(--warn);text-transform:uppercase;letter-spacing:0.08em;">Human Approval Required</strong>
              <p id="msn-approval-reason" style="margin:6px 0 8px;color:var(--text);"></p>
              <textarea id="msn-approval-note" placeholder="Optional approval note, rejection reason, or edited deliverable text..."></textarea>
              <div class="row" style="margin-top:8px;">
                <button class="btn btn-primary btn-sm" onclick="decideMission('approve')">Approve &amp; Release</button>
                <button class="btn btn-outline btn-sm" onclick="decideMission('edit')">Edit &amp; Approve</button>
                <button class="btn btn-danger btn-sm" onclick="decideMission('reject')">Reject</button>
              </div>
            </div>

            <div id="msn-verify" class="row" style="margin-bottom:10px;"></div>
            <div class="output-box" id="msn-output">No deliverable yet. Run a mission to generate a verified result.</div>
            <div id="msn-sources" style="margin-top:12px;"></div>
          </div>

          <div class="card">
            <div class="row" style="justify-content:space-between;margin-bottom:10px;">
              <h3 style="margin:0;">Mission History</h3>
              <button class="btn btn-outline btn-sm" onclick="loadMissions()">Refresh</button>
            </div>
            <div id="msn-history"><p>No missions yet.</p></div>
          </div>
        </div>
      </div>
    </section>

    <!-- 3. WORKFORCE STUDIO (Live LangGraph Streaming Graphs) -->
    <section class="view" id="studio">
      <div class="eyebrow">Multi-Agent Orchestration</div>
      <h2 class="page-title">Workforce Studio</h2>
      <p class="page-sub">Run the 6 live streaming LangGraph workflows with real-time handoff traces and pause/resume human review.</p>

      <div class="row" id="wf-tabs" style="margin-bottom:14px;"></div>
      <div class="split">
        <div class="card">
          <h3 id="wf-title">Customer Operations</h3>
          <p id="wf-desc" style="margin-bottom:10px;"></p>
          <div id="wf-std"><textarea id="wf-prompt">Hi, my customer ID is 1. Show my most recent invoice and recommend rock albums by AC/DC. I love classic rock.</textarea></div>
          <div id="wf-email" style="display:none;">
            <div class="grid-2"><input id="em-author" value="alice@company.com" placeholder="Sender" /><input id="em-subject" value="Can we meet tomorrow at 2 PM?" placeholder="Subject" /></div>
            <textarea id="em-body" style="margin-top:8px;">Hi, are you free tomorrow at 2 PM for a 30-minute API review?</textarea>
          </div>
          <div class="row" style="margin-top:10px;">
            <button class="btn btn-accent btn-sm" id="wf-run-btn" onclick="startWfStream()">Run Workflow</button>
            <span class="badge" id="wf-badge">Idle</span>
          </div>
          <div id="wf-steps" style="margin-top:14px;"></div>
        </div>
        <div class="card">
          <h3>Live Output &amp; Interrupt Review</h3>
          <div class="approval-box" id="wf-hitl">
            <strong style="font-size:12px;color:var(--warn);">Human Input / Approval Needed</strong>
            <p id="wf-hitl-prompt" style="margin:6px 0;color:var(--text);white-space:pre-wrap;"></p>
            <textarea id="wf-hitl-input" placeholder="Reply, edited JSON, or rejection reason..."></textarea>
            <div class="row" id="wf-hitl-btns" style="margin-top:8px;"></div>
          </div>
          <div class="output-box" id="wf-output">Select a workflow and run it to inspect real-time execution.</div>
        </div>
      </div>
    </section>

    <!-- 4. AGENT LIBRARY & CUSTOM BUILDER -->
    <section class="view" id="agents">
      <div class="eyebrow">FR-07 &amp; FR-08</div>
      <h2 class="page-title">Agent Library &amp; Custom Builder</h2>
      <p class="page-sub">Use curated ready-made agents or configure, test, share, and govern custom agents inside the active workspace.</p>

      <div class="split">
        <div class="card">
          <h3>Custom Agent Builder</h3>
          <label class="fl">Agent Name</label><input id="ag-name" placeholder="e.g., Client Proposal Reviewer" />
          <label class="fl">Purpose</label><input id="ag-purpose" placeholder="What outcome does this agent deliver?" />
          <label class="fl">Instructions &amp; Expected Output</label>
          <textarea id="ag-instr" placeholder="Step-by-step instructions, tone, formatting rules, and limitations..."></textarea>
          <div class="grid-2">
            <div>
              <label class="fl">Model Policy</label>
              <select id="ag-model">
                <option value="auto">Workspace Default (Auto)</option>
                <option value="gemini">Google Gemini</option>
                <option value="groq">Groq</option>
                <option value="openrouter">OpenRouter</option>
                <option value="ollama">Ollama Local</option>
              </select>
            </div>
            <div>
              <label class="fl">Visibility</label>
              <select id="ag-vis">
                <option value="workspace">Shared in Workspace</option>
                <option value="private">Private</option>
              </select>
            </div>
          </div>
          <div class="check-row">
            <label><input type="checkbox" id="ag-kb" checked /> Workspace Knowledge</label>
            <label><input type="checkbox" id="ag-web" checked /> Web Retrieval</label>
            <label><input type="checkbox" id="ag-exp" checked /> Export Deliverable</label>
            <label><input type="checkbox" id="ag-appr" /> Require Human Approval</label>
          </div>
          <div class="row" style="margin-top:14px;">
            <button class="btn btn-accent btn-sm" onclick="saveCustomAgent()">Create Agent</button>
          </div>
        </div>

        <div>
          <div class="card" style="margin-bottom:16px;">
            <h3>Custom Workspace Agents</h3>
            <div id="custom-agents-list" style="margin-top:10px;"></div>
          </div>
          <div class="card">
            <h3>Ready-Made Agent Library</h3>
            <div id="builtin-agents-list" style="margin-top:10px;"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- 5. KNOWLEDGE BASE (Workspace-Isolated RAG) -->
    <section class="view" id="knowledge">
      <div class="eyebrow">FR-10 &amp; FR-11 · Strict Tenant Isolation</div>
      <h2 class="page-title">Knowledge Base</h2>
      <p class="page-sub">Documents ingested here are chunked, indexed, and retrievable exclusively within the active workspace.</p>

      <div class="split">
        <div class="card">
          <h3>Ingest Document</h3>
          <label class="fl">Title</label><input id="kb-title" placeholder="e.g., Q4 Client Onboarding Policy" />
          <label class="fl">Source Type</label>
          <select id="kb-type">
            <option value="markdown">Markdown</option>
            <option value="text">Plain Text</option>
            <option value="policy">Internal Policy</option>
            <option value="notes">Meeting Notes</option>
          </select>
          <label class="fl">Content (paste or choose .txt/.md/.csv/.json file)</label>
          <input type="file" id="kb-file" accept=".txt,.md,.csv,.json" onchange="readKbFile(event)" style="margin-bottom:8px;" />
          <textarea id="kb-content" style="min-height:130px;" placeholder="Paste business context, SOPs, product details, or research notes..."></textarea>
          <div class="row" style="margin-top:12px;">
            <button class="btn btn-accent btn-sm" onclick="ingestDoc()">Index Document</button>
          </div>
        </div>

        <div>
          <div class="card" style="margin-bottom:16px;">
            <h3>Search Active Workspace</h3>
            <div class="row" style="margin-top:8px;">
              <input id="kb-query" placeholder="Search indexed chunks in this workspace..." style="flex:1;" />
              <button class="btn btn-primary btn-sm" onclick="searchKb()">Search</button>
            </div>
            <div id="kb-search-results" style="margin-top:12px;"></div>
          </div>
          <div class="card">
            <h3>Indexed Documents</h3>
            <div id="kb-docs-list" style="margin-top:10px;"></div>
          </div>
        </div>
      </div>
    </section>

    <!-- 6. CONTROL CENTER (Governance, Integrations, RBAC, Policy, Audit, Analytics) -->
    <section class="view" id="control">
      <div class="eyebrow">FR-06, FR-17, FR-19, FR-20, FR-21</div>
      <h2 class="page-title">Business Control Center</h2>
      <p class="page-sub">Manage tool authorization, team roles, model policies, usage/cost visibility, evaluations, and security audit records.</p>

      <div class="grid-4" style="margin-bottom:16px;">
        <div class="kpi"><div class="kpi-lbl">Total Missions</div><div class="kpi-val" id="cc-missions">0</div><div class="kpi-sub" id="cc-failed">0 failed</div></div>
        <div class="kpi"><div class="kpi-lbl">Est. Tokens</div><div class="kpi-val" id="cc-tokens">0</div><div class="kpi-sub" id="cc-cost">$0.00000 est. cost</div></div>
        <div class="kpi"><div class="kpi-lbl">Avg Latency</div><div class="kpi-val" id="cc-lat">0 ms</div><div class="kpi-sub">Across completed runs</div></div>
        <div class="kpi"><div class="kpi-lbl">Integrations</div><div class="kpi-val" id="cc-ints">0 / 0</div><div class="kpi-sub">Connected &amp; authorized</div></div>
      </div>

      <div class="grid-2" style="margin-bottom:16px;">
        <div class="card">
          <h3>Integrations &amp; Tool Permissions</h3>
          <p style="margin-bottom:10px;">Revoking an integration immediately blocks agents from calling it in this workspace.</p>
          <div id="int-list"></div>
        </div>

        <div class="card">
          <h3>Workspace Model &amp; Oversight Policy</h3>
          <label class="fl">Preferred Provider</label>
          <select id="pol-provider">
            <option value="auto">Auto (Free-First Routing)</option>
            <option value="gemini">Google Gemini</option>
            <option value="groq">Groq</option>
            <option value="openrouter">OpenRouter</option>
            <option value="ollama">Ollama Local</option>
          </select>
          <label class="fl">Preferred Model Override (optional)</label>
          <input id="pol-model" placeholder="e.g., gemini-2.5-flash" />
          <div class="check-row">
            <label><input type="checkbox" id="pol-fallback" checked /> Enable provider fallback</label>
            <label><input type="checkbox" id="pol-appr" checked /> Require approval for sensitive actions</label>
          </div>
          <div class="row" style="margin-top:12px;">
            <button class="btn btn-accent btn-sm" onclick="saveModelPolicy()">Save Policy</button>
          </div>

          <h3 style="margin-top:22px;">Evaluation Suite</h3>
          <div class="row" style="margin:8px 0;">
            <button class="btn btn-outline btn-sm" onclick="runEval(true)">Dry-Run Check</button>
            <button class="btn btn-primary btn-sm" onclick="runEval(false)">Run Live Evals</button>
          </div>
          <div id="cc-evals"></div>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h3>Team &amp; Role Management (RBAC)</h3>
          <div class="grid-3" style="margin-top:10px;">
            <input id="mem-name" placeholder="Name" />
            <input id="mem-email" placeholder="email@company.com" />
            <select id="mem-role">
              <option value="member">Member</option>
              <option value="reviewer">Reviewer / Approver</option>
              <option value="manager">Manager</option>
              <option value="admin">Administrator</option>
              <option value="owner">Owner</option>
            </select>
          </div>
          <div class="row" style="margin:8px 0 12px;">
            <button class="btn btn-accent btn-sm" onclick="addMember()">Add / Update Member</button>
          </div>
          <div id="mem-list"></div>
        </div>

        <div class="card">
          <div class="row" style="justify-content:space-between;margin-bottom:10px;">
            <h3 style="margin:0;">Audit &amp; Execution Log</h3>
            <button class="btn btn-outline btn-sm" onclick="loadControlCenter()">Refresh</button>
          </div>
          <div id="audit-list" style="max-height:360px;overflow-y:auto;"></div>
        </div>
      </div>
    </section>

    <!-- 7. BRAND SYSTEM -->
    <section class="view" id="brand">
      <div class="eyebrow">Phase 1 Foundation</div>
      <h2 class="page-title">KRICHVORA Brand System</h2>
      <p class="page-sub">Geometric K symbol, metallic silver wordmark, selective violet orbital accent. Working product name — formal trademark &amp; legal clearance pending.</p>
      <div class="grid-4">
        <div class="card"><div style="background:#090a0f;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-wordmark.svg" style="max-height:48px;max-width:100%;" alt="Wordmark" /></div><strong>Primary Wordmark</strong><p>Metallic silver lockup</p></div>
        <div class="card"><div style="background:#090a0f;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-dark.svg" style="max-height:48px;" alt="Dark mark" /></div><strong>Symbol — Dark</strong><p>Icon &amp; favicon</p></div>
        <div class="card"><div style="background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-light.svg" style="max-height:48px;" alt="Light mark" /></div><strong>Symbol — Light</strong><p>Light surfaces &amp; print</p></div>
        <div class="card"><div style="background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-mono.svg" style="max-height:48px;" alt="Mono mark" /></div><strong>Monochrome Mark</strong><p>Single-color contexts</p></div>
      </div>
    </section>
  </main>

  <footer>
    <div class="footer-inner">
      <span><strong>KRICHVORA</strong> — AI Workforce Platform · Working product name; formal legal name clearance pending before commercial release.</span>
      <div class="row">
        <a href="/brand/brand-tokens.json" target="_blank" style="color:var(--text-secondary);text-decoration:none;">Design Tokens</a>
        <a href="/api/capabilities" target="_blank" style="color:var(--text-secondary);text-decoration:none;">Capabilities API</a>
        <a href="/api/health" target="_blank" style="color:var(--text-secondary);text-decoration:none;">Health</a>
      </div>
    </div>
  </footer>

  <!-- New Workspace Modal -->
  <div class="modal-bg" id="ws-modal">
    <div class="modal">
      <h3 style="margin:0 0 10px;">Create Workspace</h3>
      <label class="fl">Name</label><input id="new-ws-name" placeholder="e.g., Marketing Agency Team" />
      <label class="fl">Type</label>
      <select id="new-ws-type"><option value="business">Business Workspace</option><option value="individual">Individual Workspace</option></select>
      <label class="fl">Description</label><input id="new-ws-desc" placeholder="Team purpose or scope" />
      <div class="row" style="margin-top:16px;justify-content:flex-end;">
        <button class="btn btn-outline btn-sm" onclick="closeModals()">Cancel</button>
        <button class="btn btn-accent btn-sm" onclick="createWorkspace()">Create</button>
      </div>
    </div>
  </div>

  <!-- Auth Modal -->
  <div class="modal-bg" id="auth-modal">
    <div class="modal">
      <h3 style="margin:0 0 10px;">Account Access</h3>
      <p style="font-size:12.5px;color:var(--text-muted);margin:0 0 8px;">Register a new isolated individual workspace or sign in to an existing account.</p>
      <label class="fl">Name (for registration)</label><input id="auth-name" placeholder="Your name" />
      <label class="fl">Email</label><input id="auth-email" placeholder="you@company.com" />
      <label class="fl">Password</label><input id="auth-pw" type="password" placeholder="Min 6 characters" />
      <div class="row" style="margin-top:16px;justify-content:space-between;">
        <button class="btn btn-outline btn-sm" onclick="closeModals()">Close</button>
        <div class="row">
          <button class="btn btn-outline btn-sm" onclick="doAuth('register')">Register</button>
          <button class="btn btn-accent btn-sm" onclick="doAuth('login')">Sign In</button>
        </div>
      </div>
    </div>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    let WORKSPACES = [];
    let ACTIVE_WS = localStorage.getItem('kv_ws') || '';
    let AUTH_TOKEN = localStorage.getItem('kv_token') || '';
    let WORKFLOWS = {};
    let ACTIVE_WF = 'music_store';
    let ACTIVE_WF_THREAD = null;
    let ACTIVE_MISSION_ID = null;

    const esc = (s) => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    const toast = (msg) => {
      const el = document.getElementById('toast');
      el.textContent = msg; el.classList.add('show');
      setTimeout(() => el.classList.remove('show'), 2800);
    };

    const apiHeaders = () => {
      const h = { 'Content-Type': 'application/json' };
      if (AUTH_TOKEN) h['Authorization'] = `Bearer ${AUTH_TOKEN}`;
      if (ACTIVE_WS) h['X-Workspace-Id'] = ACTIVE_WS;
      return h;
    };

    async function api(url, opts = {}) {
      const resp = await fetch(url, { ...opts, headers: { ...apiHeaders(), ...(opts.headers || {}) } });
      const data = await resp.json().catch(() => ({}));
      if (!resp.ok) throw new Error(data.error || `Request failed (${resp.status})`);
      return data;
    }

    function switchView(name) {
      document.querySelectorAll('.vtab').forEach(t => t.classList.toggle('active', t.dataset.view === name));
      document.querySelectorAll('.view').forEach(v => v.classList.toggle('active', v.id === `view-${name}`));
      if (name === 'missions') loadMissions();
      if (name === 'agents') loadAgents();
      if (name === 'knowledge') loadKnowledge();
      if (name === 'control') loadControlCenter();
    }

    function openWsModal() { document.getElementById('ws-modal').classList.add('open'); }
    function openAuthModal() { document.getElementById('auth-modal').classList.add('open'); }
    function closeModals() { document.querySelectorAll('.modal-bg').forEach(m => m.classList.remove('open')); }

    async function bootstrap() {
      const status = await api('/api/status');
      WORKFLOWS = status.workflows || {};
      document.getElementById('ov-model').textContent = `${status.provider.provider} · ${status.provider.model}`;
      renderWfTabs();

      const wsData = await api('/api/workspaces');
      WORKSPACES = wsData.workspaces || [];
      if (!ACTIVE_WS || !WORKSPACES.some(w => w.id === ACTIVE_WS)) {
        ACTIVE_WS = WORKSPACES[0]?.id || '';
        localStorage.setItem('kv_ws', ACTIVE_WS);
      }
      renderWorkspaceSelector();
      if (wsData.authenticated && wsData.user) {
        document.getElementById('auth-btn').textContent = wsData.user.name;
      }
      await refreshAll();
    }

    function renderWorkspaceSelector() {
      const sel = document.getElementById('ws-select');
      sel.innerHTML = WORKSPACES.map(w => `<option value="${esc(w.id)}" ${w.id===ACTIVE_WS?'selected':''}>${esc(w.name)} (${w.type})</option>`).join('');
      const cur = WORKSPACES.find(w => w.id === ACTIVE_WS);
      document.getElementById('role-badge').textContent = cur ? cur.my_role : 'member';
    }

    async function onSwitchWorkspace() {
      ACTIVE_WS = document.getElementById('ws-select').value;
      localStorage.setItem('kv_ws', ACTIVE_WS);
      renderWorkspaceSelector();
      await refreshAll();
      toast('Switched workspace (data isolated).');
    }

    async function refreshAll() {
      try {
        const [analytics, evals] = await Promise.all([api('/api/analytics'), api('/api/evals/latest')]);
        document.getElementById('ov-completed').textContent = analytics.completed_missions;
        document.getElementById('ov-awaiting').textContent = `${analytics.awaiting_approval} awaiting approval`;
        document.getElementById('ov-docs').textContent = analytics.knowledge_docs;
        document.getElementById('ov-agents').textContent = 6 + analytics.custom_agents;
        document.getElementById('ov-ints').textContent = `${analytics.connected_integrations}/${analytics.total_integrations} integrations active`;
        document.getElementById('ov-eval').textContent = typeof evals.avg_score === 'number' ? `${Math.round(evals.avg_score*100)}%` : '—';
      } catch {}
      await Promise.all([loadAgents(), loadMissions(), loadKnowledge(), loadControlCenter()]);
    }

    async function createWorkspace() {
      try {
        const ws = await api('/api/workspaces', {
          method: 'POST',
          body: JSON.stringify({
            name: document.getElementById('new-ws-name').value,
            type: document.getElementById('new-ws-type').value,
            description: document.getElementById('new-ws-desc').value,
          }),
        });
        ACTIVE_WS = ws.id;
        localStorage.setItem('kv_ws', ACTIVE_WS);
        closeModals();
        await bootstrap();
        toast(`Created workspace: ${ws.name}`);
      } catch (e) { toast(e.message); }
    }

    async function doAuth(mode) {
      try {
        const res = await api(`/api/auth/${mode}`, {
          method: 'POST',
          body: JSON.stringify({
            name: document.getElementById('auth-name').value,
            email: document.getElementById('auth-email').value,
            password: document.getElementById('auth-pw').value,
          }),
        });
        AUTH_TOKEN = res.token;
        ACTIVE_WS = res.active_workspace_id;
        localStorage.setItem('kv_token', AUTH_TOKEN);
        localStorage.setItem('kv_ws', ACTIVE_WS);
        closeModals();
        await bootstrap();
        toast(mode === 'register' ? 'Account & private workspace created.' : 'Signed in.');
      } catch (e) { toast(e.message); }
    }

    // ---- Mission Engine ----
    function launchQuickMission() {
      const val = document.getElementById('quick-mission-input').value.trim();
      if (val) document.getElementById('msn-obj').value = val;
      switchView('missions');
      runMission();
    }

    async function runMission() {
      const obj = document.getElementById('msn-obj').value.trim();
      if (!obj) return;
      document.getElementById('msn-run-btn').disabled = true;
      document.getElementById('msn-status').textContent = 'Running…';
      document.getElementById('msn-status').className = 'badge violet';
      document.getElementById('msn-steps').innerHTML = '';
      document.getElementById('msn-approval-box').classList.remove('visible');
      document.getElementById('msn-exports').style.display = 'none';
      document.getElementById('msn-verify').innerHTML = '';
      document.getElementById('msn-sources').innerHTML = '';
      document.getElementById('msn-output').textContent = 'Executing 9-stage mission lifecycle…';
      document.querySelectorAll('#mission-lifecycle .lc-pill').forEach(p => p.className = 'lc-pill');

      try {
        const resp = await fetch('/api/missions/stream', {
          method: 'POST', headers: apiHeaders(),
          body: JSON.stringify({
            objective: obj,
            deliverable_type: document.getElementById('msn-type').value,
            agent_ref: document.getElementById('msn-agent').value,
            require_approval: document.getElementById('msn-approval').checked,
          }),
        });
        const reader = resp.body.getReader();
        const dec = new TextDecoder();
        let buf = '';
        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          buf += dec.decode(value, { stream: true });
          const frames = buf.split('\n\n'); buf = frames.pop() || '';
          for (const frame of frames) {
            let ev = 'message', dataStr = '';
            for (const line of frame.split('\n')) {
              if (line.startsWith('event:')) ev = line.slice(6).trim();
              else if (line.startsWith('data:')) dataStr += line.slice(5).trim();
            }
            if (!dataStr) continue;
            const data = JSON.parse(dataStr);
            if (ev === 'start') ACTIVE_MISSION_ID = data.mission_id;
            else if (ev === 'step') {
              renderMissionStep(data);
              const pills = document.querySelectorAll('#mission-lifecycle .lc-pill');
              const p = pills[data.stage_num - 1];
              if (p) p.className = `lc-pill ${data.status}`;
            } else if (ev === 'output') {
              renderMissionDeliverable(data.text, data.sources, data.verification);
            } else if (ev === 'approval_required') {
              document.getElementById('msn-approval-reason').textContent = data.reason;
              document.getElementById('msn-approval-note').value = '';
              document.getElementById('msn-approval-box').classList.add('visible');
              document.getElementById('msn-status').textContent = 'Awaiting Approval';
              document.getElementById('msn-status').className = 'badge warn';
            } else if (ev === 'error') {
              document.getElementById('msn-status').textContent = 'Failed';
              document.getElementById('msn-status').className = 'badge err';
              document.getElementById('msn-output').textContent = data.message;
            } else if (ev === 'done') {
              showExports(data.mission_id);
              if (data.status === 'completed') {
                document.getElementById('msn-status').textContent = 'Completed';
                document.getElementById('msn-status').className = 'badge ok';
              }
            }
          }
        }
      } catch (e) { toast(e.message); }
      document.getElementById('msn-run-btn').disabled = false;
      loadMissions();
      refreshAnalyticsQuick();
    }

    function renderMissionStep(s) {
      const box = document.getElementById('msn-steps');
      const div = document.createElement('div');
      div.className = `step-card ${s.status}`;
      div.innerHTML = `<div class="step-head"><span>${s.stage_num}. ${esc(s.stage)}</span><span>${s.elapsed_ms} ms</span></div><div class="step-body">${esc(s.detail)}</div>`;
      box.appendChild(div);
    }

    function renderMissionDeliverable(text, sources, verification) {
      document.getElementById('msn-output').textContent = text || '';
      if (verification && typeof verification.score === 'number') {
        const cls = verification.passed ? 'ok' : 'warn';
        document.getElementById('msn-verify').innerHTML =
          `<span class="badge ${cls}">Verification ${Math.round(verification.score*100)}%</span>` +
          (verification.checks || []).map(c => `<span class="badge ${c.passed?'ok':'warn'}">${esc(c.check)}: ${c.passed?'Pass':'Review'}</span>`).join('');
      }
      if (sources && sources.length) {
        document.getElementById('msn-sources').innerHTML =
          `<div class="eyebrow">Sources (${sources.length})</div>` +
          sources.map((s, i) => `<div class="list-item"><div><strong>[${i+1}] ${esc(s.title)}</strong><div class="meta">${esc(s.type)} ${s.url ? '· ' + esc(s.url) : ''}</div></div></div>`).join('');
      }
    }

    function showExports(mid) {
      if (!mid) return;
      ACTIVE_MISSION_ID = mid;
      document.getElementById('msn-exports').style.display = 'flex';
      const q = `workspace_id=${encodeURIComponent(ACTIVE_WS)}`;
      document.getElementById('exp-md').href = `/api/missions/${mid}/export?format=md&${q}`;
      document.getElementById('exp-txt').href = `/api/missions/${mid}/export?format=txt&${q}`;
      document.getElementById('exp-json').href = `/api/missions/${mid}/export?format=json&${q}`;
    }

    async function decideMission(decision) {
      if (!ACTIVE_MISSION_ID) return;
      try {
        const updated = await api(`/api/missions/${ACTIVE_MISSION_ID}/decision`, {
          method: 'POST',
          body: JSON.stringify({ decision, note: document.getElementById('msn-approval-note').value }),
        });
        document.getElementById('msn-approval-box').classList.remove('visible');
        document.getElementById('msn-status').textContent = updated.status;
        document.getElementById('msn-status').className = `badge ${updated.status==='completed'?'ok':'err'}`;
        document.getElementById('msn-steps').innerHTML = '';
        (updated.steps || []).forEach(renderMissionStep);
        renderMissionDeliverable(updated.output_text, updated.sources, updated.verification);
        toast(`Mission ${updated.status}.`);
        loadMissions();
      } catch (e) { toast(e.message); }
    }

    async function loadMissions() {
      try {
        const data = await api('/api/missions');
        const box = document.getElementById('msn-history');
        if (!data.missions.length) { box.innerHTML = '<p>No missions executed in this workspace yet.</p>'; return; }
        box.innerHTML = data.missions.map(m => `
          <div class="list-item">
            <div>
              <strong>${esc(m.title)}</strong>
              <div class="meta">${esc(m.agent_name)} · ${esc(m.model)} · ~${m.est_tokens} tok · ${esc(m.created_at)}</div>
            </div>
            <div class="row">
              <span class="badge ${m.status==='completed'?'ok':(m.status==='awaiting_approval'?'warn':'err')}">${esc(m.status)}</span>
              <button class="btn btn-outline btn-sm" onclick="openMission('${esc(m.id)}')">Inspect</button>
            </div>
          </div>
        `).join('');
      } catch {}
    }

    async function openMission(mid) {
      const m = await api(`/api/missions/${mid}`);
      ACTIVE_MISSION_ID = m.id;
      document.getElementById('msn-steps').innerHTML = '';
      (m.steps || []).forEach(renderMissionStep);
      renderMissionDeliverable(m.output_text, m.sources, m.verification);
      showExports(m.id);
      document.getElementById('msn-status').textContent = m.status;
      document.getElementById('msn-status').className = `badge ${m.status==='completed'?'ok':(m.status==='awaiting_approval'?'warn':'err')}`;
      if (m.pending_approval) {
        document.getElementById('msn-approval-reason').textContent = m.pending_approval.reason || 'Approval required.';
        document.getElementById('msn-approval-box').classList.add('visible');
      } else {
        document.getElementById('msn-approval-box').classList.remove('visible');
      }
    }

    async function refreshAnalyticsQuick() {
      try {
        const a = await api('/api/analytics');
        document.getElementById('ov-completed').textContent = a.completed_missions;
        document.getElementById('ov-awaiting').textContent = `${a.awaiting_approval} awaiting approval`;
      } catch {}
    }

    // ---- Workforce Studio (Live LangGraph Graphs) ----
    function renderWfTabs() {
      document.getElementById('wf-tabs').innerHTML = Object.entries(WORKFLOWS).map(([k, m]) =>
        `<button class="btn btn-sm ${k===ACTIVE_WF?'btn-accent':'btn-outline'}" onclick="selectWf('${k}')">${esc(m.short_label || m.label)}</button>`
      ).join('');
      selectWf(ACTIVE_WF);
    }
    function selectWf(k) {
      ACTIVE_WF = k;
      document.querySelectorAll('#wf-tabs button').forEach((b, i) => {
        const key = Object.keys(WORKFLOWS)[i];
        b.className = `btn btn-sm ${key===k?'btn-accent':'btn-outline'}`;
      });
      const m = WORKFLOWS[k] || {};
      document.getElementById('wf-title').textContent = m.label || k;
      document.getElementById('wf-desc').textContent = m.description || '';
      document.getElementById('wf-std').style.display = k === 'email' ? 'none' : 'block';
      document.getElementById('wf-email').style.display = k === 'email' ? 'block' : 'none';
    }
    async function startWfStream() {
      const payload = ACTIVE_WF === 'email'
        ? { email_input: { author: document.getElementById('em-author').value, to: 'me@company.com', subject: document.getElementById('em-subject').value, email_thread: document.getElementById('em-body').value } }
        : { message: document.getElementById('wf-prompt').value };
      await consumeWfSSE(`/api/stream/${ACTIVE_WF}`, payload);
    }
    async function resumeWf(action) {
      await consumeWfSSE('/api/resume', { thread_id: ACTIVE_WF_THREAD, action, value: document.getElementById('wf-hitl-input').value });
    }
    async function consumeWfSSE(url, body) {
      document.getElementById('wf-badge').textContent = 'Running…';
      document.getElementById('wf-hitl').classList.remove('visible');
      const resp = await fetch(url, { method: 'POST', headers: apiHeaders(), body: JSON.stringify(body) });
      const reader = resp.body.getReader(); const dec = new TextDecoder(); let buf = '';
      while (true) {
        const { value, done } = await reader.read(); if (done) break;
        buf += dec.decode(value, { stream: true });
        const frames = buf.split('\n\n'); buf = frames.pop() || '';
        for (const frame of frames) {
          let ev = 'message', dataStr = '';
          for (const line of frame.split('\n')) {
            if (line.startsWith('event:')) ev = line.slice(6).trim();
            else if (line.startsWith('data:')) dataStr += line.slice(5).trim();
          }
          if (!dataStr) continue;
          const d = JSON.parse(dataStr);
          if (ev === 'start') { ACTIVE_WF_THREAD = d.thread_id; if (!d.is_resume) document.getElementById('wf-steps').innerHTML = ''; }
          else if (ev === 'step') {
            const div = document.createElement('div');
            div.className = `step-card ${d.status}`;
            div.innerHTML = `<div class="step-head"><span>${esc(d.title)}</span><span>${d.elapsed_ms||0} ms</span></div><div class="step-body">${esc((d.detail||'').slice(0,260))}</div>`;
            document.getElementById('wf-steps').appendChild(div);
          } else if (ev === 'output') document.getElementById('wf-output').textContent = d.text || '';
          else if (ev === 'interrupt') {
            document.getElementById('wf-hitl-prompt').textContent = d.prompt || '';
            document.getElementById('wf-hitl-btns').innerHTML = d.hitl_mode === 'decision'
              ? `<button class="btn btn-primary btn-sm" onclick="resumeWf('approve')">Approve</button><button class="btn btn-outline btn-sm" onclick="resumeWf('edit')">Edit</button><button class="btn btn-danger btn-sm" onclick="resumeWf('reject')">Reject</button>`
              : `<button class="btn btn-primary btn-sm" onclick="resumeWf('reply')">Send Reply</button><button class="btn btn-outline btn-sm" onclick="resumeWf('skip')">Skip</button>`;
            document.getElementById('wf-hitl').classList.add('visible');
            document.getElementById('wf-badge').textContent = 'Paused';
          } else if (ev === 'done') {
            document.getElementById('wf-badge').textContent = d.status;
            if (d.final_output) document.getElementById('wf-output').textContent = d.final_output;
          }
        }
      }
    }

    // ---- Agents Library & Builder ----
    async function loadAgents() {
      try {
        const data = await api('/api/agents');
        const sel = document.getElementById('msn-agent');
        sel.innerHTML = `<option value="auto">Auto Coordinator</option>` +
          data.custom.map(a => `<option value="${esc(a.id)}">[Custom] ${esc(a.name)}</option>`).join('') +
          data.builtin.map(a => `<option value="${esc(a.id)}">${esc(a.name)}</option>`).join('');

        document.getElementById('custom-agents-list').innerHTML = data.custom.length
          ? data.custom.map(a => `
            <div class="list-item">
              <div><strong>${esc(a.name)}</strong><div class="meta">${esc(a.purpose)} · ${esc(a.visibility)} · Model: ${esc(a.model_policy)}</div></div>
              <div class="row">
                <button class="btn btn-outline btn-sm" onclick="useAgent('${esc(a.id)}')">Run</button>
                <button class="btn btn-danger btn-sm" onclick="deleteAgent('${esc(a.id)}')">Delete</button>
              </div>
            </div>`).join('')
          : '<p>No custom agents in this workspace yet.</p>';

        document.getElementById('builtin-agents-list').innerHTML = data.builtin.map(a => `
          <div class="list-item">
            <div><strong>${esc(a.name)}</strong><div class="meta">${esc(a.category)} — ${esc(a.purpose)}</div></div>
            <button class="btn btn-outline btn-sm" onclick="useAgent('${esc(a.id)}')">Use</button>
          </div>`).join('');
      } catch {}
    }
    function useAgent(id) { document.getElementById('msn-agent').value = id; switchView('missions'); }
    async function saveCustomAgent() {
      try {
        const tools = [];
        if (document.getElementById('ag-kb').checked) tools.push('knowledge_base');
        if (document.getElementById('ag-web').checked) tools.push('web_search');
        if (document.getElementById('ag-exp').checked) tools.push('file_export');
        await api('/api/agents', {
          method: 'POST',
          body: JSON.stringify({
            name: document.getElementById('ag-name').value,
            purpose: document.getElementById('ag-purpose').value,
            instructions: document.getElementById('ag-instr').value,
            model_policy: document.getElementById('ag-model').value,
            visibility: document.getElementById('ag-vis').value,
            knowledge_enabled: document.getElementById('ag-kb').checked,
            require_approval: document.getElementById('ag-appr').checked,
            tools,
          }),
        });
        document.getElementById('ag-name').value = '';
        document.getElementById('ag-purpose').value = '';
        document.getElementById('ag-instr').value = '';
        await loadAgents();
        toast('Custom agent created.');
      } catch (e) { toast(e.message); }
    }
    async function deleteAgent(id) {
      try { await api(`/api/agents/${id}`, { method: 'DELETE' }); await loadAgents(); toast('Agent deleted.'); }
      catch (e) { toast(e.message); }
    }

    // ---- Knowledge Base ----
    function readKbFile(ev) {
      const f = ev.target.files?.[0]; if (!f) return;
      if (!document.getElementById('kb-title').value) document.getElementById('kb-title').value = f.name;
      const r = new FileReader();
      r.onload = () => { document.getElementById('kb-content').value = String(r.result || ''); };
      r.readAsText(f);
    }
    async function loadKnowledge() {
      try {
        const data = await api('/api/knowledge');
        document.getElementById('kb-docs-list').innerHTML = data.docs.length
          ? data.docs.map(d => `
            <div class="list-item">
              <div><strong>${esc(d.title)}</strong><div class="meta">${esc(d.source_type)} · ${d.chunk_count} chunks · ${esc(d.indexed_at)}</div></div>
              <button class="btn btn-danger btn-sm" onclick="deleteDoc('${esc(d.id)}')">Remove</button>
            </div>`).join('')
          : '<p>No documents indexed in this workspace yet.</p>';
      } catch {}
    }
    async function ingestDoc() {
      try {
        await api('/api/knowledge', {
          method: 'POST',
          body: JSON.stringify({
            title: document.getElementById('kb-title').value,
            source_type: document.getElementById('kb-type').value,
            content: document.getElementById('kb-content').value,
          }),
        });
        document.getElementById('kb-title').value = '';
        document.getElementById('kb-content').value = '';
        await loadKnowledge();
        toast('Document indexed in active workspace.');
      } catch (e) { toast(e.message); }
    }
    async function deleteDoc(id) {
      try { await api(`/api/knowledge/${id}`, { method: 'DELETE' }); await loadKnowledge(); toast('Document removed.'); }
      catch (e) { toast(e.message); }
    }
    async function searchKb() {
      try {
        const data = await api('/api/knowledge/search', { method: 'POST', body: JSON.stringify({ query: document.getElementById('kb-query').value }) });
        document.getElementById('kb-search-results').innerHTML = data.results.length
          ? data.results.map(r => `<div class="list-item"><div><strong>${esc(r.citation)} (score ${r.score})</strong><div class="meta">${esc(r.text.slice(0,260))}</div></div></div>`).join('')
          : '<p>No matching chunks found in this workspace.</p>';
      } catch (e) { toast(e.message); }
    }

    // ---- Control Center ----
    async function loadControlCenter() {
      try {
        const [a, ints, members, audits, ev, ws] = await Promise.all([
          api('/api/analytics'),
          api('/api/integrations'),
          api('/api/members'),
          api('/api/audit'),
          api('/api/evals/latest'),
          api('/api/workspaces'),
        ]);
        document.getElementById('cc-missions').textContent = a.total_missions;
        document.getElementById('cc-failed').textContent = `${a.failed_missions} failed`;
        document.getElementById('cc-tokens').textContent = a.est_tokens;
        document.getElementById('cc-cost').textContent = `$${a.est_cost_usd.toFixed(5)} est. cost`;
        document.getElementById('cc-lat').textContent = `${a.avg_duration_ms} ms`;
        document.getElementById('cc-ints').textContent = `${a.connected_integrations} / ${a.total_integrations}`;

        const curWs = (ws.workspaces || []).find(w => w.id === ACTIVE_WS);
        if (curWs && curWs.model_policy) {
          document.getElementById('pol-provider').value = curWs.model_policy.primary_provider || 'auto';
          document.getElementById('pol-model').value = curWs.model_policy.primary_model || '';
          document.getElementById('pol-fallback').checked = !!curWs.model_policy.fallback_enabled;
          document.getElementById('pol-appr').checked = !!curWs.model_policy.require_approval_for_external;
        }

        document.getElementById('int-list').innerHTML = ints.integrations.map(i => `
          <div class="list-item">
            <div><strong>${esc(i.name)}</strong><div class="meta">${esc(i.category)} · ${esc(i.scopes.join(', '))}</div></div>
            <div class="row">
              <span class="badge ${i.status==='connected'?'ok':'err'}">${esc(i.status)}</span>
              <button class="btn btn-outline btn-sm" onclick="toggleInt('${esc(i.key)}','${i.status==='connected'?'revoked':'connected'}')">${i.status==='connected'?'Revoke':'Connect'}</button>
            </div>
          </div>`).join('');

        document.getElementById('mem-list').innerHTML = members.members.map(m => `
          <div class="list-item">
            <div><strong>${esc(m.name)}</strong><div class="meta">${esc(m.email)}</div></div>
            <div class="row">
              <span class="badge violet">${esc(m.role)}</span>
              <button class="btn btn-danger btn-sm" onclick="removeMember('${esc(m.id)}')">Remove</button>
            </div>
          </div>`).join('');

        document.getElementById('audit-list').innerHTML = audits.logs.map(l => `
          <div class="list-item">
            <div><strong>${esc(l.action)}</strong><div class="meta">${esc(l.actor)} (${esc(l.role)}) · ${esc(l.resource_type)} ${esc(l.resource_id)} · ${esc(l.created_at)}</div></div>
          </div>`).join('') || '<p>No audit events yet.</p>';

        if (ev && ev.results) {
          document.getElementById('cc-evals').innerHTML = ev.results.map(r => `
            <div class="list-item">
              <div><strong>${esc(r.id)} · ${esc(r.suite)}</strong><div class="meta">${esc(r.actual || (r.grounded?'Grounded':'Wired'))}</div></div>
              <span class="badge ${r.score===1?'ok':''}">${r.score===null?'Ready':Math.round(r.score*100)+'%'}</span>
            </div>`).join('');
        }
      } catch (e) { toast(e.message); }
    }
    async function toggleInt(key, status) {
      try { await api(`/api/integrations/${key}`, { method: 'PATCH', body: JSON.stringify({ status }) }); await loadControlCenter(); toast(`Integration ${status}.`); }
      catch (e) { toast(e.message); }
    }
    async function saveModelPolicy() {
      try {
        await api('/api/workspaces/policy', {
          method: 'PATCH',
          body: JSON.stringify({
            primary_provider: document.getElementById('pol-provider').value,
            primary_model: document.getElementById('pol-model').value,
            fallback_enabled: document.getElementById('pol-fallback').checked,
            require_approval_for_external: document.getElementById('pol-appr').checked,
          }),
        });
        toast('Model & oversight policy saved.');
      } catch (e) { toast(e.message); }
    }
    async function addMember() {
      try {
        await api('/api/members', {
          method: 'POST',
          body: JSON.stringify({
            name: document.getElementById('mem-name').value,
            email: document.getElementById('mem-email').value,
            role: document.getElementById('mem-role').value,
          }),
        });
        document.getElementById('mem-name').value = '';
        document.getElementById('mem-email').value = '';
        await loadControlCenter();
        toast('Member saved.');
      } catch (e) { toast(e.message); }
    }
    async function removeMember(id) {
      try { await api(`/api/members/${id}`, { method: 'DELETE' }); await loadControlCenter(); toast('Member removed.'); }
      catch (e) { toast(e.message); }
    }
    async function runEval(dry) {
      try {
        toast(dry ? 'Running offline wiring check…' : 'Running live evaluations…');
        await api('/api/evals', { method: 'POST', body: JSON.stringify({ dry_run: dry }) });
        await loadControlCenter();
        await refreshAll();
        toast('Evaluations updated.');
      } catch (e) { toast(e.message); }
    }

    bootstrap();
  </script>
</body>
</html>
"""
