"""KRICHVORA — Unified AI Workforce Platform Console (Phase 1 + Phase 2 Complete).

Integrates BOTH:
  - All Phase 1 / Workforce Studio capabilities:
      * Restrained dark charcoal hero with subtle geometric violet orbital motif
        and 4-pillar Operating Principles panel
      * 6-column module rail, human-readable architectural stepper, one-click
        scenario presets, Ctrl/Cmd+Enter shortcut, Reset Thread
      * Vertical-spine live SSE Execution Trace with collapsible details
      * Rich Markdown Deliverable view, Raw/Formatted toggle, Copy button,
        HITL Approval / Edit / Reject / Reply / Skip sheet, Recent Threads bar
      * Numbered 01-10 Registered Execution Graphs directory with direct Launch
      * Zero-key External Web Search with clickable result cards & quick chips
      * 3-column Persistent Cross-Agent Memory (Inbox, Customer, Strategy) + JSON
      * Evaluation Suite KPIs & live runner
      * Phase 1 Brand System SVG showcase & pending legal clearance notice
  - All Phase 2 platform capabilities:
      * Individual & Business Workspaces switcher + Create Workspace + Auth modal
      * 9-stage KRICHVORA Mission Engine (SQLite persisted, approval, .md/.txt/.json export)
      * Ready-made Agent Library & Custom Agent Builder (CRUD, sharing, policies)
      * Workspace-isolated Knowledge Base (upload/paste, chunking, scoped search)
      * Business Control Center (Analytics, Revocable Integrations, Model Policy,
        RBAC Team & Roles, Security Audit Log, Evaluation Suite)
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
    ::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, 0.28); border-radius: 9999px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(148, 163, 184, 0.45); }

    body {
      margin: 0; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      color: var(--text); background: var(--bg); line-height: 1.5; -webkit-font-smoothing: antialiased;
    }

    @keyframes step-in { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes pulse-soft { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }

    .wordmark-text {
      font-weight: 600; letter-spacing: 0.2em; text-transform: uppercase; line-height: 1;
      background: linear-gradient(180deg, var(--silver-light) 0%, var(--silver-mid) 52%, var(--silver-dark) 100%);
      -webkit-background-clip: text; background-clip: text; color: transparent;
    }

    /* Sticky Topbar + View Nav */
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
    .view-nav { border-top: 1px solid var(--border); background: var(--bg-elevated); }
    .view-nav-inner { max-width: 1360px; margin: 0 auto; padding: 0 24px; display: flex; gap: 4px; overflow-x: auto; }
    .vtab {
      border: none; background: transparent; color: var(--text-muted); font-family: inherit;
      font-size: 13px; font-weight: 500; padding: 12px 14px; cursor: pointer; white-space: nowrap;
      border-bottom: 2px solid transparent; transition: color 0.16s, border-color 0.16s;
    }
    .vtab:hover { color: var(--text); }
    .vtab.active { color: var(--silver-light); border-bottom-color: var(--violet); }

    /* Main */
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
    .btn-outline:hover:not(:disabled) { background: rgba(255,255,255,0.05); border-color: var(--silver-mid); }
    .btn-danger { background: var(--err-bg); color: var(--err); border-color: var(--err-border); }
    .btn-sm { padding: 6px 11px; font-size: 12px; }
    .btn-lg { padding: 12px 22px; font-size: 14px; font-weight: 600; }

    .badge {
      display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px;
      border-radius: 9999px; font-size: 11px; font-weight: 500; line-height: 1.2;
      background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary);
    }
    .badge.ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .badge.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .badge.violet { background: var(--violet-soft); border-color: var(--violet-border); color: var(--violet-text); }
    .badge.err { background: var(--err-bg); border-color: var(--err-border); color: var(--err); }
    .dot { width: 6px; height: 6px; border-radius: 9999px; background: currentColor; flex-shrink: 0; }
    .dot.pulse { animation: pulse-soft 1.6s ease-in-out infinite; }

    /* Typography & Layout */
    .eyebrow { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.13em; color: var(--violet-text); margin-bottom: 6px; }
    .page-title { font-size: 30px; font-weight: 600; letter-spacing: -0.025em; margin: 0 0 6px; color: var(--silver-light); }
    .page-sub { font-size: 14px; color: var(--text-muted); margin: 0 0 22px; max-width: 740px; }
    .section-block { margin-top: 26px; }

    .card { background: var(--bg-elevated); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 20px 22px; }
    .card h3 { font-size: 16px; font-weight: 600; margin: 0 0 6px; color: var(--silver-light); }
    .card p { margin: 0; font-size: 13px; color: var(--text-muted); line-height: 1.5; }
    .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
    .grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }

    /* Overview Hero with Geometric Violet Orbital Motif + Operating Principles */
    .hero-banner {
      position: relative; overflow: hidden; border: 1px solid var(--border); border-radius: 18px;
      padding: 42px 36px; margin-bottom: 20px;
      background: radial-gradient(ellipse 65% 65% at 75% 15%, rgba(124, 58, 237, 0.16), transparent 70%), var(--bg-elevated);
    }
    .hero-orbit {
      position: absolute; top: 50%; left: 50%; width: 920px; height: 420px;
      transform: translate(-50%, -46%) rotate(-14deg); pointer-events: none; opacity: 0.4;
    }
    .hero-grid {
      position: relative; z-index: 1;
      display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 40px; align-items: center;
    }
    .hero-banner h1 { font-size: 44px; font-weight: 600; letter-spacing: -0.032em; line-height: 1.07; margin: 0 0 14px; color: var(--silver-light); }
    .hero-banner h1 .muted-accent { color: var(--silver-dark); }
    .hero-banner p.hero-copy { font-size: 15.5px; color: var(--text-secondary); max-width: 600px; margin: 0 0 24px; line-height: 1.62; }
    .hero-panel { background: rgba(11, 13, 20, 0.85); border: 1px solid var(--border); border-radius: 14px; padding: 22px; }
    .hero-panel-head { display: flex; align-items: center; justify-content: space-between; padding-bottom: 12px; margin-bottom: 14px; border-bottom: 1px solid var(--border); }
    .hero-panel-title { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--text-muted); }
    .pillar-list { display: flex; flex-direction: column; gap: 12px; }
    .pillar-item { display: grid; grid-template-columns: 26px 1fr; gap: 10px; align-items: start; }
    .pillar-num { font-size: 11.5px; font-weight: 600; color: var(--violet-text); padding-top: 2px; font-variant-numeric: tabular-nums; }
    .pillar-item strong { display: block; font-size: 13.5px; font-weight: 600; color: var(--text); margin-bottom: 1px; }
    .pillar-item span { font-size: 12.5px; color: var(--text-muted); line-height: 1.45; }

    /* KPIs */
    .kpi { background: var(--bg-elevated); border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px; display: flex; flex-direction: column; justify-content: space-between; }
    .kpi-lbl { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.09em; color: var(--text-muted); }
    .kpi-val { font-size: 28px; font-weight: 600; color: var(--silver-light); margin-top: 6px; letter-spacing: -0.02em; min-height: 34px; display: flex; align-items: flex-end; }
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

    /* Balanced 6-Column Module Rail & Stepper (Restored from Phase 1 Studio) */
    .team-rail {
      display: grid; grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 1px; background: var(--border); border: 1px solid var(--border);
      border-radius: 12px; overflow: hidden; margin-bottom: 14px;
    }
    .rail-item {
      border: none; background: var(--bg-elevated); padding: 13px 15px; text-align: left;
      cursor: pointer; display: flex; flex-direction: column; gap: 4px;
      border-top: 2px solid transparent; transition: background-color 0.15s, border-color 0.15s;
    }
    .rail-item:hover { background: var(--bg-surface); }
    .rail-item.active { background: var(--bg-surface); border-top-color: var(--violet); }
    .rail-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
    .rail-num { font-size: 11px; font-weight: 600; color: var(--text-muted); font-variant-numeric: tabular-nums; }
    .rail-item.active .rail-num { color: var(--violet-text); }
    .rail-tag { font-size: 9.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-muted); }
    .rail-name { font-size: 13px; font-weight: 600; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

    .stepper {
      display: flex; align-items: center; justify-content: space-between;
      padding: 11px 18px; border: 1px solid var(--border); border-radius: 12px;
      background: var(--bg-elevated); margin-bottom: 14px; overflow-x: auto;
    }
    .step-stage { display: inline-flex; align-items: center; gap: 8px; flex-shrink: 0; font-size: 12px; font-weight: 500; color: var(--text-muted); }
    .step-stage .s-dot {
      width: 21px; height: 21px; border-radius: 9999px; border: 1px solid var(--border-strong); background: var(--bg-input);
      display: inline-flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 600;
    }
    .step-stage.done { color: var(--ok); }
    .step-stage.done .s-dot { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .step-stage.paused { color: var(--warn); }
    .step-stage.paused .s-dot { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .step-stage.active { color: var(--text); }
    .step-stage.active .s-dot { background: var(--violet-soft); border-color: var(--violet); color: var(--violet-text); }
    .step-line { flex: 1; min-width: 18px; height: 1px; background: var(--border); margin: 0 12px; }

    /* Unified Side-by-Side Workbench */
    .workbench {
      display: grid; grid-template-columns: minmax(360px, 43%) minmax(0, 57%);
      border: 1px solid var(--border); border-radius: 16px;
      overflow: hidden; background: var(--bg-elevated); min-height: 560px;
    }
    .wb-left { background: var(--bg-elevated); border-right: 1px solid var(--border); display: flex; flex-direction: column; min-width: 0; }
    .wb-right { background: #0b0d13; display: flex; flex-direction: column; min-width: 0; }
    .composer-pane { padding: 20px 22px 16px; border-bottom: 1px solid var(--border); }
    .timeline-pane { flex: 1; display: flex; flex-direction: column; padding: 16px 22px 18px; min-height: 220px; }
    .output-head { padding: 14px 22px; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; gap: 10px; }
    .output-scroll { flex: 1; padding: 22px; overflow-y: auto; max-height: 540px; display: flex; flex-direction: column; gap: 14px; }
    .wb-footer { border-top: 1px solid var(--border); background: var(--bg-elevated); padding: 11px 22px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; }

    .presets { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 12px; }
    .preset-chip {
      font-size: 11.5px; font-weight: 500; padding: 5px 10px; border-radius: 6px;
      background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary);
      cursor: pointer; transition: border-color 0.15s, color 0.15s;
    }
    .preset-chip:hover { border-color: var(--violet-border); color: var(--text); }

    /* Vertical Spine Timeline */
    .timeline { position: relative; display: flex; flex-direction: column; gap: 10px; max-height: 310px; overflow-y: auto; padding-left: 18px; padding-right: 4px; }
    .timeline::before { content: ''; position: absolute; left: 5px; top: 8px; bottom: 8px; width: 1px; background: var(--border-strong); }
    .timeline.empty { padding-left: 0; }
    .timeline.empty::before { display: none; }
    .timeline-empty { font-size: 13px; color: var(--text-muted); line-height: 1.6; padding: 20px 14px; border: 1px dashed var(--border); border-radius: 10px; text-align: center; background: var(--bg-input); }
    .step-item { position: relative; background: var(--bg-surface); border: 1px solid var(--border); border-radius: 10px; padding: 10px 12px; animation: step-in 0.25s ease-out both; }
    .step-item::before { content: ''; position: absolute; left: -17px; top: 14px; width: 9px; height: 9px; border-radius: 9999px; background: var(--silver-mid); border: 2px solid var(--bg-elevated); }
    .step-item.kind-handoff::before { background: var(--violet); }
    .step-item.kind-router::before { background: var(--violet-text); }
    .step-item.kind-memory::before { background: var(--ok); }
    .step-item.kind-hitl::before { background: var(--warn); }
    .step-item.kind-hitl { background: var(--warn-bg); border-color: var(--warn-border); }
    .step-item.kind-memory { background: var(--ok-bg); border-color: var(--ok-border); }
    .step-top { display: flex; justify-content: space-between; font-size: 12.5px; font-weight: 600; color: var(--text); }
    .step-role { font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-muted); margin: 2px 0 4px; }
    .step-detail { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; line-height: 1.48; color: var(--text-secondary); white-space: pre-wrap; word-break: break-word; margin: 0; }
    .step-details-toggle { margin-top: 4px; }
    .step-details-toggle summary { font-size: 11px; font-weight: 500; color: var(--violet-text); cursor: pointer; }

    /* Mission Split & Cards */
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

    /* HITL Approval Sheet */
    .approval-box { display: none; border: 1px solid var(--warn-border); background: var(--warn-bg); border-radius: 12px; padding: 14px 16px; margin-bottom: 12px; }
    .approval-box.visible { display: block; }
    .hitl-prompt { font-size: 13px; line-height: 1.55; color: #fefce8; white-space: pre-wrap; background: rgba(7,8,12,0.55); border: 1px solid var(--warn-border); border-radius: 8px; padding: 10px 12px; margin: 8px 0; max-height: 170px; overflow: auto; }

    /* Markdown Output Canvas */
    .output-box { flex: 1; background: var(--bg-input); border: 1px solid var(--border); border-radius: 10px; padding: 16px; min-height: 240px; max-height: 460px; overflow-y: auto; font-size: 14px; line-height: 1.7; color: var(--text-secondary); word-break: break-word; }
    .output-box p { margin: 0 0 11px; }
    .output-box h1, .output-box h2, .output-box h3 { color: var(--silver-light); font-weight: 600; margin: 16px 0 8px; line-height: 1.25; }
    .output-box h1 { font-size: 22px; } .output-box h2 { font-size: 18px; } .output-box h3 { font-size: 15px; }
    .output-box ul, .output-box ol { margin: 6px 0 12px; padding-left: 22px; }
    .output-box li { margin: 3px 0; }
    .output-box code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; background: var(--bg-surface); border: 1px solid var(--border); border-radius: 5px; padding: 1px 5px; color: var(--silver-light); }
    .output-box pre { background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 12px; overflow-x: auto; font-size: 12.5px; }
    .output-box pre code { background: none; border: none; padding: 0; }
    .output-box a { color: var(--violet-text); text-decoration: underline; }
    .raw-pre { margin: 0; background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 14px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; line-height: 1.55; white-space: pre-wrap; color: var(--text-secondary); }

    /* Registry Index & Lists */
    .index-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
    .index-row { display: grid; grid-template-columns: 34px 1fr auto; align-items: center; gap: 12px; padding: 16px 18px; border: 1px solid var(--border); border-radius: 12px; background: var(--bg-elevated); transition: border-color 0.16s, background-color 0.16s; }
    .index-row:hover { border-color: var(--violet-border); background: var(--bg-surface); }
    .index-num { font-size: 12px; font-weight: 600; color: var(--violet-text); font-variant-numeric: tabular-nums; }
    .index-name { font-size: 14.5px; font-weight: 600; color: var(--silver-light); }
    .index-path { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-muted); margin-top: 2px; overflow-wrap: break-word; }

    .list-item { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; padding: 12px 14px; border: 1px solid var(--border); border-radius: 10px; background: var(--bg-surface); margin-bottom: 8px; }
    .list-item strong { font-size: 13.5px; color: var(--silver-light); display: block; }
    .list-item .meta { font-size: 11.5px; color: var(--text-muted); margin-top: 2px; }
    .thread-chip { border: 1px solid var(--border); background: var(--bg-surface); color: var(--text-secondary); border-radius: 6px; padding: 4px 10px; font-size: 11.5px; font-weight: 500; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; }
    .thread-chip:hover { border-color: var(--violet-border); color: var(--text); }
    .thread-chip .t-dot { width: 6px; height: 6px; border-radius: 9999px; background: var(--ok); }
    .thread-chip .t-dot.interrupted { background: var(--warn); }
    .thread-chip .t-dot.error { background: var(--err); }
    .session-meta { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-muted); }

    .mem-col { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
    .mem-col h4 { font-size: 14px; font-weight: 600; margin: 0 0 10px; color: var(--silver-light); }
    .mem-entry { font-size: 12.5px; line-height: 1.5; color: var(--text-secondary); padding: 8px 0; border-top: 1px solid var(--border); }
    .mem-entry:first-of-type { border-top: none; padding-top: 2px; }

    .toast { position: fixed; bottom: 20px; right: 20px; z-index: 90; background: var(--bg-surface); border: 1px solid var(--violet-border); color: var(--text); padding: 11px 16px; border-radius: 10px; font-size: 13px; display: none; box-shadow: 0 12px 30px rgba(0,0,0,0.6); }
    .toast.show { display: block; }
    .modal-bg { position: fixed; inset: 0; background: rgba(0,0,0,0.72); z-index: 80; display: none; align-items: center; justify-content: center; padding: 20px; }
    .modal-bg.open { display: flex; }
    .modal { width: 100%; max-width: 440px; background: var(--bg-elevated); border: 1px solid var(--border-strong); border-radius: 16px; padding: 24px; }

    footer { border-top: 1px solid var(--border); padding: 34px 24px; background: var(--bg-elevated); }
    .footer-inner { max-width: 1360px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--text-muted); }

    @media (max-width: 1100px) {
      .hero-grid, .workbench, .split { grid-template-columns: 1fr; }
      .wb-left { border-right: none; border-bottom: 1px solid var(--border); }
      .team-rail { grid-template-columns: repeat(3, minmax(0, 1fr)); }
      .grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .grid-3 { grid-template-columns: 1fr; }
    }
    @media (max-width: 820px) {
      .grid-2, .index-grid, .grid-4 { grid-template-columns: 1fr; }
      .hero-banner h1 { font-size: 32px; }
    }
    @media (max-width: 600px) {
      .team-rail { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
  </style>
</head>
<body>
  <!-- Sticky Header + Workspace Switcher -->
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
        <button class="vtab" data-view="agents" onclick="switchView('agents')">Agents &amp; Registry</button>
        <button class="vtab" data-view="knowledge" onclick="switchView('knowledge')">Knowledge &amp; Search</button>
        <button class="vtab" data-view="memory" onclick="switchView('memory')">Memory</button>
        <button class="vtab" data-view="validation" onclick="switchView('validation')">Validation (P3)</button>
        <button class="vtab" data-view="control" onclick="switchView('control')">Control Center</button>
        <button class="vtab" data-view="brand" onclick="switchView('brand')">Brand System</button>
      </div>
    </nav>
  </header>

  <main>
    <!-- 1. OVERVIEW (Phase 1 Hero + Operating Principles + Phase 2 KPIs & Quick Launch) -->
    <section class="view active" id="view-overview">
      <div class="hero-banner">
        <svg class="hero-orbit" viewBox="0 0 920 420" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <ellipse cx="460" cy="210" rx="430" ry="138" stroke="rgba(203,213,225,0.16)" stroke-width="1"/>
          <ellipse cx="460" cy="210" rx="330" ry="104" stroke="#8b5cf6" stroke-opacity="0.48" stroke-width="1.4"/>
          <ellipse cx="460" cy="210" rx="220" ry="68" stroke="rgba(167,139,250,0.28)" stroke-width="1"/>
        </svg>
        <div class="hero-grid">
          <div>
            <div class="eyebrow">AI Workforce Platform</div>
            <h1>Turn complex work into <span class="muted-accent">coordinated intelligent execution.</span></h1>
            <p class="hero-copy">
              KRICHVORA coordinates intelligent agents, models, workspace-isolated business context, and
              authorized tools to deliver verified, traceable work—with human oversight and full execution visibility.
            </p>
            <div class="row" style="margin-bottom:20px;">
              <button class="btn btn-primary btn-lg" onclick="switchView('missions')">Launch Mission Engine</button>
              <button class="btn btn-outline btn-lg" onclick="switchView('studio')">Open Workforce Studio</button>
              <button class="btn btn-outline btn-lg" onclick="switchView('agents')">Browse 10 Graphs</button>
            </div>
            <div class="row" id="ov-runtime-badges">
              <span class="badge"><span class="dot pulse"></span> Checking active runtime…</span>
            </div>
          </div>

          <aside class="hero-panel" aria-label="Operating principles">
            <div class="hero-panel-head">
              <span class="hero-panel-title">Operating Principles</span>
              <span class="badge violet">Phase 1 + Phase 2</span>
            </div>
            <div class="pillar-list">
              <div class="pillar-item"><span class="pillar-num">01</span><div><strong>Coordinated Execution</strong><span>Specialized agents collaborate via explicit routing and a 9-stage Mission Engine.</span></div></div>
              <div class="pillar-item"><span class="pillar-num">02</span><div><strong>Verified Outputs</strong><span>Retrieval grading, grounding checks, and automated evaluations surface claim quality.</span></div></div>
              <div class="pillar-item"><span class="pillar-num">03</span><div><strong>Human Oversight</strong><span>Sensitive actions and clarifications pause for RBAC-gated review, edits, or approval.</span></div></div>
              <div class="pillar-item"><span class="pillar-num">04</span><div><strong>Isolated &amp; Measurable</strong><span>Workspace data isolation, revocable tools, usage visibility, and audit records.</span></div></div>
            </div>
          </aside>
        </div>
      </div>

      <div class="grid-4" style="margin-bottom:18px;">
        <div class="kpi"><div class="kpi-lbl">Missions Completed</div><div class="kpi-val" id="ov-completed">0</div><div class="kpi-sub" id="ov-awaiting">0 awaiting approval</div></div>
        <div class="kpi"><div class="kpi-lbl">Knowledge Docs</div><div class="kpi-val" id="ov-docs">0</div><div class="kpi-sub">Strictly isolated per workspace</div></div>
        <div class="kpi"><div class="kpi-lbl">Agents &amp; Graphs</div><div class="kpi-val" id="ov-agents">10</div><div class="kpi-sub" id="ov-ints">0 integrations active</div></div>
        <div class="kpi"><div class="kpi-lbl">Evaluation Score</div><div class="kpi-val" id="ov-eval">—</div><div class="kpi-sub" id="ov-model">Loading model…</div></div>
      </div>

      <div class="grid-2">
        <div class="card">
          <h3>Quick Mission Launch</h3>
          <p style="margin-bottom:10px;">Run a full 9-stage mission directly inside the active workspace.</p>
          <input id="quick-mission-input" placeholder="e.g., Summarize our Operating Handbook approval policy with citations" />
          <div class="row" style="margin-top:10px;">
            <button class="btn btn-accent btn-sm" onclick="launchQuickMission()">Start Mission</button>
            <button class="btn btn-outline btn-sm" onclick="switchView('knowledge')">Search Web &amp; Knowledge</button>
          </div>
        </div>
        <div class="card">
          <h3>Integrated Platform Capabilities</h3>
          <div class="row" style="margin-top:10px;">
            <span class="badge ok">Individual &amp; Business Workspaces</span>
            <span class="badge ok">9-Stage Mission Engine</span>
            <span class="badge ok">6 Live LangGraph Teams</span>
            <span class="badge ok">10 Registered Graphs</span>
            <span class="badge ok">Custom Agent Builder</span>
            <span class="badge ok">Tenant-Isolated RAG</span>
            <span class="badge ok">Zero-Key Web Search</span>
            <span class="badge ok">Persistent Memory</span>
            <span class="badge ok">RBAC, Revocation &amp; Audit</span>
            <span class="badge ok">Deliverable Exports</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 2. MISSION ENGINE (Phase 2 9-Stage Lifecycle) -->
    <section class="view" id="view-missions">
      <div class="eyebrow">Central Execution Concept · FR-03 to FR-16, FR-21, FR-22</div>
      <h2 class="page-title">KRICHVORA Mission Engine</h2>
      <p class="page-sub">Submit an objective to run the 9-stage lifecycle: Input → Intent → Plan → Agent &amp; Model → Controlled Execution → Verification → Human Approval → Delivery → Execution Record.</p>

      <div class="lifecycle" id="mission-lifecycle">
        <span class="lc-pill">1 Input</span><span class="lc-pill">2 Intent</span><span class="lc-pill">3 Plan</span>
        <span class="lc-pill">4 Agent &amp; Model</span><span class="lc-pill">5 Execute</span><span class="lc-pill">6 Verify</span>
        <span class="lc-pill">7 Approve</span><span class="lc-pill">8 Deliver</span><span class="lc-pill">9 Record</span>
      </div>

      <div class="split">
        <div class="card">
          <h3>New Mission</h3>
          <label class="fl" for="msn-obj">Objective</label>
          <textarea id="msn-obj">Summarize our KRICHVORA Operating Handbook approval policy and quarterly priorities as an executive brief with citations.</textarea>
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

    <!-- 3. WORKFORCE STUDIO (Full Restored Phase 1 Live Multi-Agent Workbench) -->
    <section class="view" id="view-studio">
      <div class="eyebrow">Live Multi-Agent Orchestration · SSE + Human Oversight</div>
      <h2 class="page-title">Workforce Studio</h2>
      <p class="page-sub">Select any operational module below to watch live routing decisions, specialist handoffs, tool calls, memory updates, and human approval checkpoints side by side.</p>

      <div class="team-rail" id="team-rail"></div>
      <div class="stepper" id="stepper"></div>

      <div class="workbench">
        <div class="wb-left">
          <div class="composer-pane">
            <div class="row" style="justify-content:space-between;margin-bottom:6px;">
              <h3 id="wf-title" style="margin:0;font-size:20px;">Customer Operations</h3>
              <span class="badge" id="wf-badge"><span class="dot"></span> Idle</span>
            </div>
            <p id="wf-desc" style="margin:0 0 8px;"></p>
            <div class="presets" id="preset-chips"></div>

            <div id="wf-std">
              <label class="fl" for="wf-prompt">Work Objective</label>
              <textarea id="wf-prompt"></textarea>
            </div>
            <div id="wf-email" style="display:none;">
              <div class="grid-2">
                <div><label class="fl" for="em-author">Sender</label><input id="em-author" value="alice@company.com" /></div>
                <div><label class="fl" for="em-subject">Subject</label><input id="em-subject" value="Can we meet tomorrow at 2 PM?" /></div>
              </div>
              <label class="fl" for="em-body">Message Thread</label>
              <textarea id="em-body">Hi, are you free tomorrow at 2 PM for a 30-minute API review?</textarea>
            </div>

            <div class="row" style="justify-content:space-between;margin-top:12px;">
              <div class="row">
                <button class="btn btn-accent btn-sm" id="wf-run-btn" onclick="startWfStream()">Run Workflow</button>
                <button class="btn btn-outline btn-sm" onclick="clearStudio()">Reset</button>
              </div>
              <span class="session-meta">Ctrl / ⌘ + Enter</span>
            </div>
          </div>

          <div class="timeline-pane">
            <div class="row" style="justify-content:space-between;margin-bottom:10px;">
              <span class="eyebrow" style="margin:0;">Execution Trace</span>
              <span class="badge" id="wf-step-counter" style="padding:3px 9px;">0 steps</span>
            </div>
            <div class="timeline empty" id="wf-steps">
              <div class="timeline-empty">Routing decisions, specialist handoffs, tool calls, and memory updates stream here in real time.</div>
            </div>
          </div>
        </div>

        <div class="wb-right">
          <div class="output-head">
            <div class="row">
              <h3 style="margin:0;">Deliverable</h3>
              <span class="badge" id="wf-timer" style="display:none;"></span>
            </div>
            <div class="row">
              <button class="btn btn-outline btn-sm" id="wf-raw-btn" onclick="toggleWfRaw()">Raw</button>
              <button class="btn btn-outline btn-sm" id="wf-copy-btn" onclick="copyWfOutput()">Copy</button>
            </div>
          </div>
          <div class="output-scroll">
            <div class="approval-box" id="wf-hitl">
              <strong style="font-size:11px;color:var(--warn);text-transform:uppercase;letter-spacing:0.09em;">Paused — Human Review Required</strong>
              <div class="hitl-prompt" id="wf-hitl-prompt"></div>
              <textarea id="wf-hitl-input" placeholder="Reply, edited JSON payload, or rejection note..."></textarea>
              <div class="row" id="wf-hitl-btns" style="margin-top:8px;"></div>
            </div>
            <div class="output-box" id="wf-output">Ready to execute. Select a module and run a scenario to inspect live handoffs.</div>
            <pre class="raw-pre" id="wf-raw" style="display:none;"></pre>
          </div>
          <div class="wb-footer">
            <div class="row" id="threads-bar"><span class="session-meta">No runs in this session yet.</span></div>
            <span class="session-meta" id="wf-thread-lbl">new session</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 4. AGENTS LIBRARY, CUSTOM BUILDER & 10-GRAPH REGISTRY -->
    <section class="view" id="view-agents">
      <div class="eyebrow">FR-07, FR-08, FR-18 &amp; LangGraph Registry</div>
      <h2 class="page-title">Agents, Custom Builder &amp; Workflow Registry</h2>
      <p class="page-sub">Use ready-made modules, build &amp; share custom workspace agents, and launch any of the 10 registered execution graphs.</p>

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

      <!-- Restored Numbered 01-10 Execution Graphs Directory -->
      <div class="section-block">
        <div class="eyebrow">langgraph.json Registry</div>
        <h3 style="font-size:20px;margin:0 0 12px;">Ten Registered Execution Graphs</h3>
        <div class="index-grid" id="graph-list"></div>
      </div>
    </section>

    <!-- 5. KNOWLEDGE BASE + EXTERNAL WEB SEARCH (Both Phase 1 & Phase 2 Integrated!) -->
    <section class="view" id="view-knowledge">
      <div class="eyebrow">FR-10, FR-11 &amp; Zero-Key External Retrieval</div>
      <h2 class="page-title">Knowledge Base &amp; Web Search</h2>
      <p class="page-sub">Manage strictly isolated workspace documents AND search external web sources with DuckDuckGo, Instant Answer, docs fallback, and Wikipedia.</p>

      <div class="split">
        <div class="card">
          <h3>Ingest Workspace Document</h3>
          <label class="fl">Title</label><input id="kb-title" placeholder="e.g., Q4 Client Onboarding Policy" />
          <label class="fl">Source Type</label>
          <select id="kb-type">
            <option value="markdown">Markdown</option>
            <option value="text">Plain Text</option>
            <option value="policy">Internal Policy</option>
            <option value="notes">Meeting Notes</option>
          </select>
          <label class="fl">Content (paste or choose .txt / .md / .csv / .json)</label>
          <input type="file" id="kb-file" accept=".txt,.md,.csv,.json" onchange="readKbFile(event)" style="margin-bottom:8px;" />
          <textarea id="kb-content" style="min-height:130px;" placeholder="Paste business context, SOPs, product details, or research notes..."></textarea>
          <div class="row" style="margin-top:12px;">
            <button class="btn btn-accent btn-sm" onclick="ingestDoc()">Index Document</button>
          </div>
          <div style="margin-top:16px;padding-top:14px;border-top:1px solid var(--border);">
            <div class="eyebrow">One-Click Starter Packs</div>
            <p style="margin-bottom:8px;">Idempotently load free, curated packs into the active workspace only:</p>
            <div class="row">
              <button class="btn btn-outline btn-sm" onclick="loadStarterPack('sops')">Business SOPs</button>
              <button class="btn btn-outline btn-sm" onclick="loadStarterPack('product_docs')">KRICHVORA Docs</button>
              <button class="btn btn-outline btn-sm" onclick="loadStarterPack('free_datasets')">Free Datasets (8)</button>
              <button class="btn btn-primary btn-sm" onclick="loadStarterPack('all')">Load All Packs</button>
            </div>
          </div>
        </div>

        <div>
          <div class="card" style="margin-bottom:16px;">
            <h3>Search Active Workspace (Tenant-Isolated)</h3>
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

      <!-- Restored External Web Search Panel -->
      <div class="card section-block">
        <div class="eyebrow">External Retrieval (No API Key Needed)</div>
        <h3>Web Search</h3>
        <p style="margin-bottom:10px;">DuckDuckGo HTML, Instant Answer API, documentation fallback, and Wikipedia (auto-upgrades to Tavily when keyed).</p>
        <div class="row" style="margin-bottom:10px;">
          <input id="web-search-q" value="LangGraph multi-agent workflows" placeholder="Search external sources..." style="flex:1;" />
          <button class="btn btn-primary btn-sm" onclick="runWebSearch()">Search Web</button>
        </div>
        <div class="presets" style="margin-top:0;">
          <button class="preset-chip" onclick="document.getElementById('web-search-q').value='LangGraph multi-agent workflows';runWebSearch()">Multi-agent orchestration</button>
          <button class="preset-chip" onclick="document.getElementById('web-search-q').value='Deep Agents harness';runWebSearch()">Agent harness</button>
          <button class="preset-chip" onclick="document.getElementById('web-search-q').value='Self-Corrective RAG';runWebSearch()">Grounded RAG</button>
        </div>
        <div id="web-search-results"></div>
      </div>

      <!-- Live Free Academic & Market Research Connector (arXiv + OpenAlex) -->
      <div class="card section-block">
        <div class="eyebrow">Live Open-Access Research (Zero Key)</div>
        <h3>arXiv &amp; OpenAlex Papers</h3>
        <p style="margin-bottom:10px;">Search peer-reviewed metadata and open-access preprints, then save any paper straight into this workspace's Knowledge Base.</p>
        <div class="row" style="margin-bottom:10px;">
          <input id="paper-q" value="multi-agent LLM orchestration" placeholder="Search scholarly or market research topic..." style="flex:1;" />
          <select id="paper-src" style="width:140px;">
            <option value="all">All Sources</option>
            <option value="arxiv">arXiv</option>
            <option value="openalex">OpenAlex</option>
          </select>
          <button class="btn btn-accent btn-sm" onclick="searchPapers()">Search Papers</button>
        </div>
        <div class="presets" style="margin-top:0;">
          <button class="preset-chip" onclick="document.getElementById('paper-q').value='multi-agent LLM orchestration';searchPapers()">Multi-agent LLMs</button>
          <button class="preset-chip" onclick="document.getElementById('paper-q').value='retrieval augmented generation grounding';searchPapers()">Grounded RAG</button>
          <button class="preset-chip" onclick="document.getElementById('paper-q').value='AI agent evaluation benchmarks';searchPapers()">Agent evals</button>
        </div>
        <div id="paper-results"></div>
      </div>

      <!-- Live Public Data Hub (Europe PMC, Hacker News, RSS/Atom, World Bank, SEC EDGAR) -->
      <div class="card section-block">
        <div class="eyebrow">Live Zero-Key Public Data Feeds</div>
        <h3>Europe PMC, Hacker News, RSS, World Bank &amp; SEC EDGAR</h3>
        <p style="margin-bottom:10px;">Fetch live open-access research, startup trends, syndication feeds, macroeconomic stats, or public filings and save any item directly to your Knowledge Base.</p>
        <div class="row" style="margin-bottom:10px;">
          <select id="live-src" style="width:190px;" onchange="setLivePlaceholder()">
            <option value="hackernews">Hacker News Top</option>
            <option value="europepmc">Europe PMC Papers</option>
            <option value="rss">RSS / Atom Feed</option>
            <option value="worldbank">World Bank Open Data</option>
            <option value="sec">SEC EDGAR Filings</option>
          </select>
          <input id="live-q" placeholder="Optional title filter (leave blank for top stories)" style="flex:1;" />
          <button class="btn btn-accent btn-sm" onclick="fetchLiveData()">Fetch Live</button>
        </div>
        <div class="presets" style="margin-top:0;">
          <button class="preset-chip" onclick="quickLive('hackernews','')">HN Top Stories</button>
          <button class="preset-chip" onclick="quickLive('europepmc','artificial intelligence agents')">Europe PMC: AI</button>
          <button class="preset-chip" onclick="quickLive('rss','langchain')">RSS: LangChain Blog</button>
          <button class="preset-chip" onclick="quickLive('worldbank','IND NY.GDP.MKTP.CD')">World Bank: India GDP</button>
          <button class="preset-chip" onclick="quickLive('sec','MSFT')">SEC: MSFT Filings</button>
        </div>
        <div id="live-results"></div>
      </div>
    </section>

    <!-- 6. PERSISTENT CROSS-AGENT MEMORY (Restored Dedicated Tab!) -->
    <section class="view" id="view-memory">
      <div class="eyebrow">Cross-Thread Context Stores</div>
      <div class="row" style="justify-content:space-between;margin-bottom:14px;">
        <div>
          <h2 class="page-title" style="margin:0;">Persistent Memory</h2>
          <p class="page-sub" style="margin:4px 0 0;">Live notes and preference profiles retained across runs by Executive Inbox, Customer Operations, and Strategy &amp; Content.</p>
        </div>
        <div class="row">
          <button class="btn btn-outline btn-sm" onclick="loadMemory()">Refresh</button>
          <button class="btn btn-outline btn-sm" onclick="toggleMemRaw()">JSON</button>
        </div>
      </div>
      <div class="grid-3" id="mem-cards"></div>
      <pre class="raw-pre" id="mem-raw" style="display:none;margin-top:16px;max-height:280px;overflow:auto;"></pre>
    </section>

    <!-- 7. PHASE 3 MARKET VALIDATION (Honest Customer Evidence Workbench) -->
    <section class="view" id="view-validation">
      <div class="row" style="justify-content:space-between;align-items:flex-end;margin-bottom:14px;">
        <div>
          <div class="eyebrow">Phase 3 · Market Research &amp; Differentiation</div>
          <h2 class="page-title" style="margin:0;">Market Validation Workbench</h2>
          <p class="page-sub" style="margin:4px 0 0;">Record real customer interviews, track H1–H5 hypotheses, compute weighted opportunity scores, and design pilots. No synthetic interviews are pre-filled.</p>
        </div>
        <div class="row">
          <span class="badge warn" id="p3-rec-badge">PENDING</span>
          <button class="btn btn-outline btn-sm" id="p3-exp-md" onclick="p3ExportReport('md')">Decision Report .md</button>
          <button class="btn btn-outline btn-sm" id="p3-exp-json" onclick="p3ExportReport('json')">Export .json</button>
        </div>
      </div>

      <div class="grid-4" style="margin-bottom:16px;">
        <div class="kpi"><div class="kpi-lbl">Interviews Completed</div><div class="kpi-val" id="p3-iv-cnt">0 / 20</div><div class="kpi-sub">4 segments × 5 target</div></div>
        <div class="kpi"><div class="kpi-lbl">Recurring Problems</div><div class="kpi-val" id="p3-rec-cnt">0 / 12</div><div class="kpi-sub" id="p3-rec-den">0 of 0 completed</div></div>
        <div class="kpi"><div class="kpi-lbl">Prototype Reviews</div><div class="kpi-val" id="p3-proto-cnt">0 / 8</div><div class="kpi-sub">Willing to test prototype</div></div>
        <div class="kpi"><div class="kpi-lbl">Pilot Commitments</div><div class="kpi-val" id="p3-pilot-cnt">0 / 3</div><div class="kpi-sub" id="p3-lead-uc">Use case: Pending evidence</div></div>
      </div>

      <div class="card" style="margin-bottom:16px;">
        <div class="row" style="justify-content:space-between;margin-bottom:8px;">
          <h3 style="margin:0;">Segment Coverage &amp; Recommendation</h3>
          <span class="session-meta" id="p3-rec-reason"></span>
        </div>
        <div class="grid-4" id="p3-segments"></div>
      </div>

      <!-- Interview Register + Guide -->
      <div class="split" style="margin-bottom:16px;">
        <div class="card">
          <h3>Log Customer Interview (18-Field Register)</h3>
          <div class="grid-2">
            <div><label class="fl">Segment</label><select id="p3-seg"><option value="founders">Founders / Business Owners</option><option value="operations">Operations / Team Managers</option><option value="consultants">Consultants / Independents</option><option value="tech_leaders">Tech / AI Decision-Makers</option></select></div>
            <div><label class="fl">Date</label><input id="p3-date" type="date" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Participant Role</label><input id="p3-role" placeholder="e.g., Head of Operations" /></div>
            <div><label class="fl">Organization Type</label><input id="p3-org" placeholder="e.g., 15-person marketing agency" /></div>
          </div>
          <label class="fl">Problem (participant's own words)</label><textarea id="p3-prob" style="min-height:60px;" placeholder="Direct quote or exact description..."></textarea>
          <div class="grid-2">
            <div><label class="fl">Recent Example</label><input id="p3-ex" placeholder="Last real occurrence" /></div>
            <div><label class="fl">Frequency</label><input id="p3-freq" placeholder="e.g., 3x/week" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Current Tools &amp; Workarounds</label><input id="p3-tools" placeholder="Slack, Sheets, ChatGPT, Zapier..." /></div>
            <div><label class="fl">Time / Cost / Impact</label><input id="p3-impact" placeholder="e.g., 6 hrs/week, delayed client decks" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Current Failure Points</label><input id="p3-fail" placeholder="Where it breaks or stalls" /></div>
            <div><label class="fl">Required Integrations</label><input id="p3-int" placeholder="Gmail, Notion, HubSpot..." /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Security / Privacy / Approval Needs</label><input id="p3-sec" placeholder="SSO, data isolation, human review..." /></div>
            <div><label class="fl">Reaction to Neutral Concept</label><input id="p3-react" placeholder="What resonated or felt unclear" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Main Objections</label><input id="p3-obj" placeholder="Trust, cost, switching effort..." /></div>
            <div><label class="fl">Evidence of Willingness to Test</label><input id="p3-wtt" placeholder="Concrete prototype review commitment" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Evidence of Willingness to Pay</label><input id="p3-wtp" placeholder="Budget owner, paid pilot or pricing signal" /></div>
            <div><label class="fl">Agreed Next Step</label><input id="p3-next" placeholder="e.g., Prototype review Jan 5" /></div>
          </div>
          <label class="fl">Researcher Interpretation</label><input id="p3-interp" placeholder="Separate from direct participant observations" />
          <div class="check-row">
            <label><input type="checkbox" id="p3-consent" /> Consent obtained to take notes (required)</label>
            <label><input type="checkbox" id="p3-f-rec" /> Specific recurring problem</label>
            <label><input type="checkbox" id="p3-f-proto" /> Willing to review prototype</label>
            <label><input type="checkbox" id="p3-f-pilot" /> Concrete pilot commitment</label>
          </div>
          <div class="row" style="margin-top:12px;">
            <button class="btn btn-accent btn-sm" onclick="p3SaveInterview()">Save Interview Record</button>
          </div>
        </div>

        <div>
          <div class="card" style="margin-bottom:16px;">
            <h3>Logged Interviews</h3>
            <div id="p3-interviews-list" style="margin-top:8px;max-height:360px;overflow-y:auto;"></div>
          </div>
          <div class="card">
            <h3>Interview Guide &amp; Neutral Concept Script</h3>
            <details style="margin-top:8px;"><summary style="cursor:pointer;color:var(--violet-text);font-size:13px;font-weight:500;">Show opening script, 15 core questions &amp; concept test</summary><div id="p3-guide-body" style="margin-top:10px;font-size:12.5px;color:var(--text-secondary);line-height:1.6;"></div></details>
          </div>
        </div>
      </div>

      <!-- Hypotheses H1-H5 & Weighted Opportunity Scoring -->
      <div class="grid-2" style="margin-bottom:16px;">
        <div class="card">
          <h3>Validation Hypotheses (H1–H5)</h3>
          <p style="margin-bottom:10px;">Do not mark validated from compliments alone—link specific evidence and commitments.</p>
          <div id="p3-hypotheses"></div>
        </div>
        <div class="card">
          <h3>Weighted Opportunity Comparison (1–5)</h3>
          <p style="margin-bottom:10px;">Formula: Σ (score ÷ 5 × weight) across 7 criteria (100% total).</p>
          <div id="p3-opportunities"></div>
        </div>
      </div>

      <!-- Pilot Design Template & Checklist -->
      <div class="grid-2">
        <div class="card">
          <h3>Pilot Design Template</h3>
          <div class="grid-2">
            <div><label class="fl">Organization / Participant</label><input id="pl-org" placeholder="Acme Agency" /></div>
            <div><label class="fl">Segment &amp; Role</label><input id="pl-role" placeholder="Operations Manager" /></div>
          </div>
          <label class="fl">Problem Being Addressed</label><input id="pl-prob" placeholder="Weekly client research & reporting bottleneck" />
          <div class="grid-2">
            <div><label class="fl">Existing Workflow &amp; Tools</label><input id="pl-exist" placeholder="Manual Docs, Slack, Sheets..." /></div>
            <div><label class="fl">Proposed KRICHVORA Workflow</label><input id="pl-prop" placeholder="Agent research -> cite -> review -> brief" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Baseline Time / Cost / Error</label><input id="pl-base" placeholder="8 hrs/week manual" /></div>
            <div><label class="fl">Required Integrations &amp; Access</label><input id="pl-int" placeholder="Authorized KB, web search, export" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Success Metric &amp; Target</label><input id="pl-metric" placeholder="Cut prep time 40% with cited output" /></div>
            <div><label class="fl">Pilot Duration</label><input id="pl-dur" placeholder="e.g., 2 weeks" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Human Approval Points</label><input id="pl-appr" placeholder="Manager approves before send" /></div>
            <div><label class="fl">Data Handling &amp; Consent</label><input id="pl-consent" placeholder="Test data only / DPA signed" /></div>
          </div>
          <div class="grid-2">
            <div><label class="fl">Paid / Unpaid Status</label><select id="pl-paid"><option value="discussion">In Discussion</option><option value="unpaid_pilot">Unpaid Pilot</option><option value="paid_pilot">Paid Pilot</option></select></div>
            <div><label class="fl">Owner &amp; Decision-Maker</label><input id="pl-owner" placeholder="VP Ops" /></div>
          </div>
          <label class="fl">Next Agreed Action &amp; Date</label><input id="pl-next" placeholder="Kickoff 2027-01-10" />
          <div class="row" style="margin-top:10px;">
            <button class="btn btn-accent btn-sm" onclick="p3SavePilot()">Add Pilot Record</button>
          </div>
          <div id="p3-pilots-list" style="margin-top:12px;"></div>
        </div>
        <div class="card">
          <h3>Phase 3 Completion Checklist</h3>
          <div id="p3-checklist" style="margin-top:10px;"></div>
        </div>
      </div>
    </section>

    <!-- 8. CONTROL CENTER (Governance, Integrations, RBAC, Policy, Evals, Audit, Analytics) -->
    <section class="view" id="view-control">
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

    <!-- 8. BRAND SYSTEM (Phase 1 Assets) -->
    <section class="view" id="view-brand">
      <div class="eyebrow">Phase 1 Foundation</div>
      <h2 class="page-title">KRICHVORA Brand System</h2>
      <p class="page-sub">Geometric K symbol, metallic silver wordmark, selective violet orbital accent. Working product name — formal trademark &amp; legal clearance pending prior to commercial launch.</p>
      <div class="grid-4">
        <div class="card"><div style="background:#090a0f;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-wordmark.svg" style="max-height:48px;max-width:100%;" alt="Wordmark" /></div><strong>Primary Wordmark</strong><p>Metallic silver lockup · <a href="/brand/krichvora-wordmark.svg" target="_blank" style="color:var(--violet-text);">SVG</a></p></div>
        <div class="card"><div style="background:#090a0f;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-dark.svg" style="max-height:48px;" alt="Dark mark" /></div><strong>Symbol — Dark</strong><p>Icon &amp; favicon · <a href="/brand/krichvora-mark-dark.svg" target="_blank" style="color:var(--violet-text);">SVG</a></p></div>
        <div class="card"><div style="background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-light.svg" style="max-height:48px;" alt="Light mark" /></div><strong>Symbol — Light</strong><p>Light surfaces · <a href="/brand/krichvora-mark-light.svg" target="_blank" style="color:var(--violet-text);">SVG</a></p></div>
        <div class="card"><div style="background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-mono.svg" style="max-height:48px;" alt="Mono mark" /></div><strong>Monochrome Mark</strong><p>Single-color · <a href="/brand/krichvora-mark-mono.svg" target="_blank" style="color:var(--violet-text);">SVG</a></p></div>
      </div>
    </section>
  </main>

  <footer>
    <div class="footer-inner">
      <span><strong>KRICHVORA</strong> — AI Workforce Platform · Working product name; formal trademark and legal clearance pending before commercial release.</span>
      <div class="row">
        <a href="/brand/brand-tokens.json" target="_blank" style="color:var(--text-secondary);text-decoration:none;">Design Tokens</a>
        <a href="/api/capabilities" target="_blank" style="color:var(--text-secondary);text-decoration:none;">Capabilities API</a>
        <a href="/api/status" target="_blank" style="color:var(--text-secondary);text-decoration:none;">Runtime Status</a>
        <a href="/api/health" target="_blank" style="color:var(--text-secondary);text-decoration:none;">Health</a>
      </div>
    </div>
  </footer>

  <!-- Modals -->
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
    let WF_STEP_COUNT = 0;
    let WF_RAW_TEXT = '';
    let WF_SHOW_RAW = false;

    const GRAPH_TO_WF = {
      'Music Store Supervisor with Memory and Verification': 'music_store',
      'Music Store Supervisor with Verification': 'music_store',
      'Music Store Supervisor': 'music_store',
      'Research Agent': 'research',
      'Deep Agent': 'deep_agent',
      'Email Agent': 'email',
      'Self-Corrective RAG Agent': 'rag',
      '101 Weather Agent': 'assistant',
    };

    const PRESETS = {
      music_store: [
        { label: 'Verified Account #1', text: 'Hi, my customer ID is 1. Show my most recent invoice and recommend rock albums by AC/DC. I love classic rock.' },
        { label: 'Account Verification Review', text: 'I want to check my past invoices and get jazz recommendations.' },
        { label: 'Catalog Lookup (Queen)', text: 'Customer email is luisg@embraer.com.br. What albums do you have by Queen?' },
      ],
      research: [
        { label: 'Architecture Brief', text: 'Research what LangGraph is used for, its core components, and multi-agent patterns. Write a concise structured report with sources.' },
        { label: 'Clarification Review', text: 'Compare AI agent frameworks.' },
      ],
      deep_agent: [
        { label: 'LinkedIn Post + Approval', text: 'Use the linkedin-post skill to write a sharp LinkedIn post about why context engineering beats giant prompts in AI agents. Save it to /final_report.md.' },
        { label: 'Executive Thread', text: 'Use the twitter-post skill to draft a 4-tweet thread explaining multi-agent supervisor architectures.' },
      ],
      email: [
        { label: 'Meeting Request (Respond)', author: 'alice@company.com', subject: 'Can we meet tomorrow at 2 PM?', body: 'Hi, are you free tomorrow at 2 PM for a 30-minute API review?' },
        { label: 'HR Notice (Review)', author: 'hr@company.com', subject: 'Reminder: Benefits enrollment closes Friday', body: 'FYI, please review your benefits portal before Friday 5 PM.' },
        { label: 'Promotional (Ignore)', author: 'deals@promo.example', subject: '50% OFF limited flash sale!', body: 'Click now for huge discounts.' },
      ],
      rag: [
        { label: 'Orchestration Overview', text: 'What is LangGraph used for?' },
        { label: 'Harness Capabilities', text: 'What features does Deep Agents provide?' },
      ],
      assistant: [
        { label: 'Tokyo Weather + Picks', text: 'What is the weather in Tokyo (35.6762, 139.6503) and recommend a sci-fi movie for Alice?' },
        { label: 'London Weather + Picks', text: 'Check London weather (51.5074, -0.1278) and suggest a comedy for Bob.' },
      ],
    };

    const esc = (s) => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    const toast = (msg) => { const el = document.getElementById('toast'); el.textContent = msg; el.classList.add('show'); setTimeout(() => el.classList.remove('show'), 2800); };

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

    function renderMarkdown(raw) {
      const text = String(raw || '').trim();
      if (!text) return '';
      const blocks = [];
      let work = text.replace(/```([\s\S]*?)```/g, (_, code) => {
        const idx = blocks.length;
        blocks.push(`<pre><code>${esc(code.replace(/^\w+\n/, ''))}</code></pre>`);
        return `\u0000BLOCK${idx}\u0000`;
      });
      const fmtInline = (s) => esc(s)
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(/\*([^*]+)\*/g, '<em>$1</em>')
        .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
      const lines = work.split('\n');
      let html = '', listType = null;
      const closeList = () => { if (listType) { html += `</${listType}>`; listType = null; } };
      for (const rawLine of lines) {
        const line = rawLine.trim();
        if (!line) { closeList(); continue; }
        const bm = line.match(/^\u0000BLOCK(\d+)\u0000$/);
        if (bm) { closeList(); html += blocks[Number(bm[1])]; continue; }
        if (line.startsWith('### ')) { closeList(); html += `<h3>${fmtInline(line.slice(4))}</h3>`; continue; }
        if (line.startsWith('## ')) { closeList(); html += `<h2>${fmtInline(line.slice(3))}</h2>`; continue; }
        if (line.startsWith('# ')) { closeList(); html += `<h1>${fmtInline(line.slice(2))}</h1>`; continue; }
        if (/^[-*]\s+/.test(line)) { if (listType !== 'ul') { closeList(); html += '<ul>'; listType = 'ul'; } html += `<li>${fmtInline(line.replace(/^[-*]\s+/, ''))}</li>`; continue; }
        if (/^\d+\.\s+/.test(line)) { if (listType !== 'ol') { closeList(); html += '<ol>'; listType = 'ol'; } html += `<li>${fmtInline(line.replace(/^\d+\.\s+/, ''))}</li>`; continue; }
        closeList(); html += `<p>${fmtInline(line)}</p>`;
      }
      closeList();
      return html;
    }

    document.addEventListener('keydown', (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
        const id = document.activeElement?.id;
        if (['wf-prompt', 'em-body', 'em-subject', 'em-author'].includes(id)) { e.preventDefault(); startWfStream(); }
        if (id === 'msn-obj') { e.preventDefault(); runMission(); }
      }
    });

    function switchView(name) {
      document.querySelectorAll('.vtab').forEach(t => t.classList.toggle('active', t.dataset.view === name));
      document.querySelectorAll('.view').forEach(v => v.classList.toggle('active', v.id === `view-${name}`));
      if (name === 'missions') loadMissions();
      if (name === 'studio') refreshThreads();
      if (name === 'agents') loadAgents();
      if (name === 'knowledge') loadKnowledge();
      if (name === 'memory') loadMemory();
      if (name === 'validation') loadValidation();
      if (name === 'control') loadControlCenter();
    }

    function openWsModal() { document.getElementById('ws-modal').classList.add('open'); }
    function openAuthModal() { document.getElementById('auth-modal').classList.add('open'); }
    function closeModals() { document.querySelectorAll('.modal-bg').forEach(m => m.classList.remove('open')); }

    async function bootstrap() {
      const status = await api('/api/status');
      WORKFLOWS = status.workflows || {};
      const prov = status.provider || {};
      document.getElementById('ov-model').textContent = `${prov.provider} · ${prov.model}`;
      document.getElementById('ov-runtime-badges').innerHTML =
        `<span class="badge ${prov.provider==='unconfigured'?'warn':'ok'}"><span class="dot pulse"></span> Active model · ${esc(prov.model)}</span>` +
        `<span class="badge">Retrieval · ${esc(prov.search_backend)}</span>` +
        `<span class="badge violet">10 Workflows · Human Oversight</span>`;

      renderTeamRail();
      renderGraphRegistry(status.graphs || {});

      const wsData = await api('/api/workspaces');
      WORKSPACES = wsData.workspaces || [];
      if (!ACTIVE_WS || !WORKSPACES.some(w => w.id === ACTIVE_WS)) {
        ACTIVE_WS = WORKSPACES[0]?.id || '';
        localStorage.setItem('kv_ws', ACTIVE_WS);
      }
      renderWorkspaceSelector();
      if (wsData.authenticated && wsData.user) document.getElementById('auth-btn').textContent = wsData.user.name;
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
        document.getElementById('ov-agents').textContent = `${10 + analytics.custom_agents}`;
        document.getElementById('ov-ints').textContent = `${analytics.connected_integrations}/${analytics.total_integrations} integrations active`;
        document.getElementById('ov-eval').textContent = typeof evals.avg_score === 'number' ? `${Math.round(evals.avg_score*100)}%` : '—';
      } catch {}
      await Promise.all([loadAgents(), loadMissions(), loadKnowledge(), loadMemory(), loadControlCenter(), refreshThreads()]);
    }

    async function createWorkspace() {
      try {
        const ws = await api('/api/workspaces', { method: 'POST', body: JSON.stringify({ name: document.getElementById('new-ws-name').value, type: document.getElementById('new-ws-type').value, description: document.getElementById('new-ws-desc').value }) });
        ACTIVE_WS = ws.id; localStorage.setItem('kv_ws', ACTIVE_WS); closeModals(); await bootstrap(); toast(`Created workspace: ${ws.name}`);
      } catch (e) { toast(e.message); }
    }

    async function doAuth(mode) {
      try {
        const res = await api(`/api/auth/${mode}`, { method: 'POST', body: JSON.stringify({ name: document.getElementById('auth-name').value, email: document.getElementById('auth-email').value, password: document.getElementById('auth-pw').value }) });
        AUTH_TOKEN = res.token; ACTIVE_WS = res.active_workspace_id;
        localStorage.setItem('kv_token', AUTH_TOKEN); localStorage.setItem('kv_ws', ACTIVE_WS);
        closeModals(); await bootstrap(); toast(mode === 'register' ? 'Account & private workspace created.' : 'Signed in.');
      } catch (e) { toast(e.message); }
    }

    // ---- Mission Engine ----
    function launchQuickMission() {
      const val = document.getElementById('quick-mission-input').value.trim();
      if (val) document.getElementById('msn-obj').value = val;
      switchView('missions'); runMission();
    }

    async function runMission() {
      const obj = document.getElementById('msn-obj').value.trim(); if (!obj) return;
      document.getElementById('msn-run-btn').disabled = true;
      document.getElementById('msn-status').textContent = 'Running…'; document.getElementById('msn-status').className = 'badge violet';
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
          body: JSON.stringify({ objective: obj, deliverable_type: document.getElementById('msn-type').value, agent_ref: document.getElementById('msn-agent').value, require_approval: document.getElementById('msn-approval').checked }),
        });
        const reader = resp.body.getReader(); const dec = new TextDecoder(); let buf = '';
        while (true) {
          const { value, done } = await reader.read(); if (done) break;
          buf += dec.decode(value, { stream: true });
          const frames = buf.split('\n\n'); buf = frames.pop() || '';
          for (const frame of frames) {
            let ev = 'message', dataStr = '';
            for (const line of frame.split('\n')) { if (line.startsWith('event:')) ev = line.slice(6).trim(); else if (line.startsWith('data:')) dataStr += line.slice(5).trim(); }
            if (!dataStr) continue;
            const d = JSON.parse(dataStr);
            if (ev === 'start') ACTIVE_MISSION_ID = d.mission_id;
            else if (ev === 'step') { renderMissionStep(d); const p = document.querySelectorAll('#mission-lifecycle .lc-pill')[d.stage_num - 1]; if (p) p.className = `lc-pill ${d.status}`; }
            else if (ev === 'output') renderMissionDeliverable(d.text, d.sources, d.verification);
            else if (ev === 'approval_required') { document.getElementById('msn-approval-reason').textContent = d.reason; document.getElementById('msn-approval-note').value = ''; document.getElementById('msn-approval-box').classList.add('visible'); document.getElementById('msn-status').textContent = 'Awaiting Approval'; document.getElementById('msn-status').className = 'badge warn'; }
            else if (ev === 'error') { document.getElementById('msn-status').textContent = 'Failed'; document.getElementById('msn-status').className = 'badge err'; document.getElementById('msn-output').textContent = d.message; }
            else if (ev === 'done') { showExports(d.mission_id); if (d.status === 'completed') { document.getElementById('msn-status').textContent = 'Completed'; document.getElementById('msn-status').className = 'badge ok'; } }
          }
        }
      } catch (e) { toast(e.message); }
      document.getElementById('msn-run-btn').disabled = false; loadMissions();
    }

    function renderMissionStep(s) {
      const box = document.getElementById('msn-steps');
      const div = document.createElement('div');
      div.className = `step-card ${s.status}`;
      div.innerHTML = `<div class="step-head"><span>${s.stage_num}. ${esc(s.stage)}</span><span>${s.elapsed_ms} ms</span></div><div class="step-body">${esc(s.detail)}</div>`;
      box.appendChild(div);
    }

    function renderMissionDeliverable(text, sources, verification) {
      document.getElementById('msn-output').innerHTML = renderMarkdown(text || '') || 'No content.';
      if (verification && typeof verification.score === 'number') {
        document.getElementById('msn-verify').innerHTML =
          `<span class="badge ${verification.passed?'ok':'warn'}">Verification ${Math.round(verification.score*100)}%</span>` +
          (verification.checks || []).map(c => `<span class="badge ${c.passed?'ok':'warn'}">${esc(c.check)}: ${c.passed?'Pass':'Review'}</span>`).join('');
      }
      if (sources && sources.length) {
        document.getElementById('msn-sources').innerHTML = `<div class="eyebrow">Sources (${sources.length})</div>` +
          sources.map((s, i) => `<div class="list-item"><div><strong>[${i+1}] ${esc(s.title)}</strong><div class="meta">${esc(s.type)} ${s.url ? '· ' + esc(s.url) : ''}</div></div></div>`).join('');
      }
    }

    function showExports(mid) {
      if (!mid) return; ACTIVE_MISSION_ID = mid;
      document.getElementById('msn-exports').style.display = 'flex';
      const q = `workspace_id=${encodeURIComponent(ACTIVE_WS)}`;
      document.getElementById('exp-md').href = `/api/missions/${mid}/export?format=md&${q}`;
      document.getElementById('exp-txt').href = `/api/missions/${mid}/export?format=txt&${q}`;
      document.getElementById('exp-json').href = `/api/missions/${mid}/export?format=json&${q}`;
    }

    async function decideMission(decision) {
      if (!ACTIVE_MISSION_ID) return;
      try {
        const u = await api(`/api/missions/${ACTIVE_MISSION_ID}/decision`, { method: 'POST', body: JSON.stringify({ decision, note: document.getElementById('msn-approval-note').value }) });
        document.getElementById('msn-approval-box').classList.remove('visible');
        document.getElementById('msn-status').textContent = u.status; document.getElementById('msn-status').className = `badge ${u.status==='completed'?'ok':'err'}`;
        document.getElementById('msn-steps').innerHTML = ''; (u.steps || []).forEach(renderMissionStep);
        renderMissionDeliverable(u.output_text, u.sources, u.verification);
        toast(`Mission ${u.status}.`); loadMissions();
      } catch (e) { toast(e.message); }
    }

    async function loadMissions() {
      try {
        const d = await api('/api/missions');
        document.getElementById('msn-history').innerHTML = d.missions.length
          ? d.missions.map(m => `<div class="list-item"><div><strong>${esc(m.title)}</strong><div class="meta">${esc(m.agent_name)} · ${esc(m.model)} · ~${m.est_tokens} tok · ${esc(m.created_at)}</div></div><div class="row"><span class="badge ${m.status==='completed'?'ok':(m.status==='awaiting_approval'?'warn':'err')}">${esc(m.status)}</span><button class="btn btn-outline btn-sm" onclick="openMission('${esc(m.id)}')">Inspect</button></div></div>`).join('')
          : '<p>No missions executed in this workspace yet.</p>';
      } catch {}
    }

    async function openMission(mid) {
      const m = await api(`/api/missions/${mid}`); ACTIVE_MISSION_ID = m.id;
      document.getElementById('msn-steps').innerHTML = ''; (m.steps || []).forEach(renderMissionStep);
      renderMissionDeliverable(m.output_text, m.sources, m.verification); showExports(m.id);
      document.getElementById('msn-status').textContent = m.status;
      document.getElementById('msn-status').className = `badge ${m.status==='completed'?'ok':(m.status==='awaiting_approval'?'warn':'err')}`;
      if (m.pending_approval) { document.getElementById('msn-approval-reason').textContent = m.pending_approval.reason || 'Approval required.'; document.getElementById('msn-approval-box').classList.add('visible'); }
      else document.getElementById('msn-approval-box').classList.remove('visible');
    }

    // ---- Workforce Studio (Restored Complete Phase 1 Workbench) ----
    function renderTeamRail() {
      document.getElementById('team-rail').innerHTML = Object.entries(WORKFLOWS).map(([k, m]) => `
        <button class="rail-item ${k===ACTIVE_WF?'active':''}" data-wf="${esc(k)}" onclick="selectWf('${esc(k)}')">
          <div class="rail-top"><span class="rail-num">${esc(m.index || '•')}</span><span class="rail-tag">${esc(m.tag || m.kind)}</span></div>
          <div class="rail-name">${esc(m.short_label || m.label)}</div>
        </button>`).join('');
      selectWf(ACTIVE_WF);
    }

    function renderStepper(wf, activeNode = '', status = '') {
      const meta = WORKFLOWS[wf] || {};
      const stages = meta.pipeline || [], keys = meta.pipeline_keys || [];
      document.getElementById('stepper').innerHTML = stages.map((lbl, i) => {
        const key = (keys[i] || lbl).toLowerCase(); const nlc = (activeNode || '').toLowerCase();
        let cls = 'step-stage';
        if (nlc && (nlc.includes(key) || key.includes(nlc.split('_')[0]))) cls += status === 'paused' ? ' paused' : (status === 'running' ? ' active' : ' done');
        return `<div class="${cls}"><span class="s-dot">${String(i+1).padStart(2,'0')}</span><span>${esc(lbl)}</span></div>` + (i < stages.length - 1 ? `<div class="step-line"></div>` : '');
      }).join('');
    }

    function selectWf(k) {
      ACTIVE_WF = k;
      document.querySelectorAll('.rail-item').forEach(b => b.classList.toggle('active', b.dataset.wf === k));
      const m = WORKFLOWS[k] || {};
      document.getElementById('wf-title').textContent = m.label || k;
      document.getElementById('wf-desc').textContent = m.description || '';
      renderStepper(k);
      document.getElementById('wf-std').style.display = k === 'email' ? 'none' : 'block';
      document.getElementById('wf-email').style.display = k === 'email' ? 'block' : 'none';
      const chips = PRESETS[k] || [];
      document.getElementById('preset-chips').innerHTML = chips.map((c, idx) => `<button class="preset-chip" onclick="applyPreset(${idx})">${esc(c.label)}</button>`).join('');
      if (chips.length) applyPreset(0);
      document.getElementById('wf-hitl').classList.remove('visible');
    }

    function applyPreset(idx) {
      const p = (PRESETS[ACTIVE_WF] || [])[idx]; if (!p) return;
      if (ACTIVE_WF === 'email') {
        document.getElementById('em-author').value = p.author || '';
        document.getElementById('em-subject').value = p.subject || '';
        document.getElementById('em-body').value = p.body || '';
      } else document.getElementById('wf-prompt').value = p.text || '';
    }

    function setWfOutput(text) {
      WF_RAW_TEXT = text || '';
      document.getElementById('wf-output').innerHTML = WF_RAW_TEXT ? renderMarkdown(WF_RAW_TEXT) : 'Ready to execute. Select a module and run a scenario to inspect live handoffs.';
      document.getElementById('wf-raw').textContent = WF_RAW_TEXT;
    }
    function toggleWfRaw() {
      WF_SHOW_RAW = !WF_SHOW_RAW;
      document.getElementById('wf-output').style.display = WF_SHOW_RAW ? 'none' : 'block';
      document.getElementById('wf-raw').style.display = WF_SHOW_RAW ? 'block' : 'none';
      document.getElementById('wf-raw-btn').textContent = WF_SHOW_RAW ? 'Formatted' : 'Raw';
    }
    function copyWfOutput() {
      navigator.clipboard?.writeText(WF_RAW_TEXT || '');
      const b = document.getElementById('wf-copy-btn'); b.textContent = 'Copied'; setTimeout(() => { b.textContent = 'Copy'; }, 1400);
    }
    function clearStudio() {
      ACTIVE_WF_THREAD = null; WF_STEP_COUNT = 0;
      document.getElementById('wf-thread-lbl').textContent = 'new session';
      document.getElementById('wf-timer').style.display = 'none';
      document.getElementById('wf-step-counter').textContent = '0 steps';
      document.getElementById('wf-badge').innerHTML = '<span class="dot"></span> Idle'; document.getElementById('wf-badge').className = 'badge';
      const tl = document.getElementById('wf-steps'); tl.classList.add('empty');
      tl.innerHTML = '<div class="timeline-empty">Routing decisions, specialist handoffs, tool calls, and memory updates stream here in real time.</div>';
      setWfOutput(''); renderStepper(ACTIVE_WF); document.getElementById('wf-hitl').classList.remove('visible');
    }

    function appendWfStep(s) {
      const tl = document.getElementById('wf-steps');
      if (WF_STEP_COUNT === 0) { tl.innerHTML = ''; tl.classList.remove('empty'); }
      WF_STEP_COUNT += 1;
      document.getElementById('wf-step-counter').textContent = `${WF_STEP_COUNT} step${WF_STEP_COUNT===1?'':'s'}`;
      const det = String(s.detail || '').trim();
      const shortDet = det.length > 180 ? det.slice(0, 180) + '…' : det;
      const detHtml = det.length > 180
        ? `<pre class="step-detail">${esc(shortDet)}</pre><details class="step-details-toggle"><summary>Show full detail</summary><pre class="step-detail" style="margin-top:4px;">${esc(det)}</pre></details>`
        : `<pre class="step-detail">${esc(det)}</pre>`;
      const div = document.createElement('div');
      div.className = `step-item kind-${s.kind || 'agent'}`;
      div.innerHTML = `<div class="step-top"><span>${esc(s.title)}</span><span class="session-meta">${s.elapsed_ms||0} ms</span></div><div class="step-role">${esc(s.agent_role)}</div>${detHtml}`;
      tl.appendChild(div); tl.scrollTop = tl.scrollHeight;
      renderStepper(ACTIVE_WF, s.node, s.status);
    }

    async function startWfStream() {
      const payload = ACTIVE_WF === 'email'
        ? { email_input: { author: document.getElementById('em-author').value, to: 'me@company.com', subject: document.getElementById('em-subject').value, email_thread: document.getElementById('em-body').value } }
        : { message: document.getElementById('wf-prompt').value };
      await consumeWfSSE(`/api/stream/${ACTIVE_WF}`, payload);
    }
    async function resumeWf(action) {
      document.getElementById('wf-hitl').classList.remove('visible');
      await consumeWfSSE('/api/resume', { thread_id: ACTIVE_WF_THREAD, action, value: document.getElementById('wf-hitl-input').value });
    }
    async function consumeWfSSE(url, body) {
      document.getElementById('wf-run-btn').disabled = true;
      document.getElementById('wf-badge').className = 'badge violet'; document.getElementById('wf-badge').innerHTML = '<span class="dot pulse"></span> Running…';
      try {
        const resp = await fetch(url, { method: 'POST', headers: apiHeaders(), body: JSON.stringify(body) });
        const reader = resp.body.getReader(); const dec = new TextDecoder(); let buf = '';
        while (true) {
          const { value, done } = await reader.read(); if (done) break;
          buf += dec.decode(value, { stream: true });
          const frames = buf.split('\n\n'); buf = frames.pop() || '';
          for (const frame of frames) {
            let ev = 'message', dataStr = '';
            for (const line of frame.split('\n')) { if (line.startsWith('event:')) ev = line.slice(6).trim(); else if (line.startsWith('data:')) dataStr += line.slice(5).trim(); }
            if (!dataStr) continue;
            const d = JSON.parse(dataStr);
            if (ev === 'start') {
              ACTIVE_WF_THREAD = d.thread_id; document.getElementById('wf-thread-lbl').textContent = d.thread_id;
              if (!d.is_resume) { WF_STEP_COUNT = 0; document.getElementById('wf-steps').innerHTML = ''; setWfOutput('Coordinating agents…'); document.getElementById('wf-timer').style.display = 'none'; }
            } else if (ev === 'step') appendWfStep(d);
            else if (ev === 'output') setWfOutput(d.text || '');
            else if (ev === 'interrupt') {
              document.getElementById('wf-hitl-prompt').textContent = d.prompt || '';
              document.getElementById('wf-hitl-input').value = (d.action_requests && d.action_requests[0]?.args) ? JSON.stringify(d.action_requests[0].args, null, 2) : '';
              document.getElementById('wf-hitl-btns').innerHTML = d.hitl_mode === 'decision'
                ? `<button class="btn btn-primary btn-sm" onclick="resumeWf('approve')">Approve</button><button class="btn btn-outline btn-sm" onclick="resumeWf('edit')">Edit &amp; Execute</button><button class="btn btn-danger btn-sm" onclick="resumeWf('reject')">Reject</button>`
                : `<button class="btn btn-primary btn-sm" onclick="resumeWf('reply')">Send Reply &amp; Continue</button><button class="btn btn-outline btn-sm" onclick="resumeWf('skip')">Skip / Close</button>`;
              document.getElementById('wf-hitl').classList.add('visible');
              document.getElementById('wf-badge').className = 'badge warn'; document.getElementById('wf-badge').innerHTML = '<span class="dot pulse"></span> Awaiting Review';
            } else if (ev === 'error') { appendWfStep({ title: 'Runtime Error', agent_role: 'System', kind: 'hitl', detail: d.message, status: 'paused' }); }
            else if (ev === 'done') {
              const tp = document.getElementById('wf-timer'); tp.style.display = 'inline-flex'; tp.textContent = `${(d.total_ms/1000).toFixed(1)}s`;
              if (d.final_output) setWfOutput(d.final_output);
              document.getElementById('wf-badge').className = `badge ${d.status==='interrupted'?'warn':'ok'}`;
              document.getElementById('wf-badge').innerHTML = `<span class="dot"></span> ${d.status==='interrupted'?'Awaiting Review':'Completed'}`;
            }
          }
        }
      } catch (e) { toast(e.message); }
      document.getElementById('wf-run-btn').disabled = false;
      refreshThreads(); loadMemory();
    }

    async function refreshThreads() {
      try {
        const r = await api('/api/threads');
        document.getElementById('threads-bar').innerHTML = r.threads?.length
          ? r.threads.slice(0, 6).map(t => `<button class="thread-chip" onclick="openThread('${esc(t.thread_id)}')"><span class="t-dot ${esc(t.status)}"></span>${esc(t.label)} · ${t.steps_count}</button>`).join('')
          : '<span class="session-meta">No runs in this session yet.</span>';
      } catch {}
    }

    async function openThread(tid) {
      const t = await api(`/api/threads/${encodeURIComponent(tid)}`);
      selectWf(t.workflow); ACTIVE_WF_THREAD = t.thread_id; document.getElementById('wf-thread-lbl').textContent = tid;
      WF_STEP_COUNT = 0; document.getElementById('wf-steps').innerHTML = ''; (t.steps || []).forEach(appendWfStep);
      setWfOutput(t.final_output || '');
    }

    // ---- 10-Graph Registry + Agents Library & Builder ----
    function renderGraphRegistry(graphs) {
      document.getElementById('graph-list').innerHTML = Object.entries(graphs).map(([name, path], i) => {
        const wf = GRAPH_TO_WF[name];
        const act = wf ? `<button class="btn btn-outline btn-sm" onclick="selectWf('${wf}');switchView('studio')">Launch</button>` : `<span style="font-size:11.5px;color:var(--text-muted);">Sub-workflow</span>`;
        return `<div class="index-row"><div class="index-num">${String(i+1).padStart(2,'0')}</div><div><div class="index-name">${esc(name)}</div><div class="index-path">${esc(path).replace(/\//g,'/<wbr>')}</div></div><div>${act}</div></div>`;
      }).join('');
    }

    async function loadAgents() {
      try {
        const data = await api('/api/agents');
        document.getElementById('msn-agent').innerHTML = `<option value="auto">Auto Coordinator</option>` +
          data.custom.map(a => `<option value="${esc(a.id)}">[Custom] ${esc(a.name)}</option>`).join('') +
          data.builtin.map(a => `<option value="${esc(a.id)}">${esc(a.name)}</option>`).join('');
        document.getElementById('custom-agents-list').innerHTML = data.custom.length
          ? data.custom.map(a => `<div class="list-item"><div><strong>${esc(a.name)}</strong><div class="meta">${esc(a.purpose)} · ${esc(a.visibility)} · Model: ${esc(a.model_policy)}</div></div><div class="row"><button class="btn btn-outline btn-sm" onclick="useAgent('${esc(a.id)}')">Run</button><button class="btn btn-danger btn-sm" onclick="deleteAgent('${esc(a.id)}')">Delete</button></div></div>`).join('')
          : '<p>No custom agents in this workspace yet.</p>';
        document.getElementById('builtin-agents-list').innerHTML = data.builtin.map(a => `<div class="list-item"><div><strong>${esc(a.name)}</strong><div class="meta">${esc(a.category)} — ${esc(a.purpose)}</div></div><button class="btn btn-outline btn-sm" onclick="useAgent('${esc(a.id)}')">Use</button></div>`).join('');
      } catch {}
    }
    function useAgent(id) { document.getElementById('msn-agent').value = id; switchView('missions'); }
    async function saveCustomAgent() {
      try {
        const tools = [];
        if (document.getElementById('ag-kb').checked) tools.push('knowledge_base');
        if (document.getElementById('ag-web').checked) tools.push('web_search');
        if (document.getElementById('ag-exp').checked) tools.push('file_export');
        await api('/api/agents', { method: 'POST', body: JSON.stringify({ name: document.getElementById('ag-name').value, purpose: document.getElementById('ag-purpose').value, instructions: document.getElementById('ag-instr').value, model_policy: document.getElementById('ag-model').value, visibility: document.getElementById('ag-vis').value, knowledge_enabled: document.getElementById('ag-kb').checked, require_approval: document.getElementById('ag-appr').checked, tools }) });
        document.getElementById('ag-name').value = ''; document.getElementById('ag-purpose').value = ''; document.getElementById('ag-instr').value = '';
        await loadAgents(); toast('Custom agent created.');
      } catch (e) { toast(e.message); }
    }
    async function deleteAgent(id) { try { await api(`/api/agents/${id}`, { method: 'DELETE' }); await loadAgents(); toast('Agent deleted.'); } catch (e) { toast(e.message); } }

    // ---- Knowledge Base & External Web Search ----
    function readKbFile(ev) {
      const f = ev.target.files?.[0]; if (!f) return;
      if (!document.getElementById('kb-title').value) document.getElementById('kb-title').value = f.name;
      const r = new FileReader(); r.onload = () => { document.getElementById('kb-content').value = String(r.result || ''); }; r.readAsText(f);
    }
    async function loadKnowledge() {
      try {
        const data = await api('/api/knowledge');
        document.getElementById('kb-docs-list').innerHTML = data.docs.length
          ? data.docs.map(d => `<div class="list-item"><div><strong>${esc(d.title)}</strong><div class="meta">${esc(d.source_type)} · ${d.chunk_count} chunks · ${esc(d.indexed_at)}</div></div><button class="btn btn-danger btn-sm" onclick="deleteDoc('${esc(d.id)}')">Remove</button></div>`).join('')
          : '<p>No documents indexed in this workspace yet.</p>';
      } catch {}
    }
    async function ingestDoc() {
      try {
        await api('/api/knowledge', { method: 'POST', body: JSON.stringify({ title: document.getElementById('kb-title').value, source_type: document.getElementById('kb-type').value, content: document.getElementById('kb-content').value }) });
        document.getElementById('kb-title').value = ''; document.getElementById('kb-content').value = ''; await loadKnowledge(); toast('Document indexed in active workspace.');
      } catch (e) { toast(e.message); }
    }
    async function deleteDoc(id) { try { await api(`/api/knowledge/${id}`, { method: 'DELETE' }); await loadKnowledge(); toast('Document removed.'); } catch (e) { toast(e.message); } }
    async function searchKb() {
      try {
        const data = await api('/api/knowledge/search', { method: 'POST', body: JSON.stringify({ query: document.getElementById('kb-query').value }) });
        document.getElementById('kb-search-results').innerHTML = data.results.length
          ? data.results.map(r => `<div class="list-item"><div><strong>${esc(r.citation)} (score ${r.score})</strong><div class="meta">${esc(r.text.slice(0,260))}</div></div></div>`).join('')
          : '<p>No matching chunks found in this workspace.</p>';
      } catch (e) { toast(e.message); }
    }
    async function runWebSearch() {
      const box = document.getElementById('web-search-results'); box.innerHTML = '<p>Searching…</p>';
      try {
        const r = await api('/api/search', { method: 'POST', body: JSON.stringify({ query: document.getElementById('web-search-q').value }) });
        box.innerHTML = r.results.length
          ? r.results.map(item => `<div class="list-item"><div><a href="${esc(item.url)}" target="_blank" rel="noopener" style="color:var(--silver-light);font-weight:600;text-decoration:none;">${esc(item.title)}</a><div class="meta">${esc(item.source)} · ${esc(item.content)}</div></div></div>`).join('')
          : '<p>No web results returned.</p>';
      } catch (e) { box.innerHTML = `<p>${esc(e.message)}</p>`; }
    }
    let LAST_PAPERS = [];
    async function loadStarterPack(pack) {
      try {
        const r = await api('/api/knowledge/load-pack', { method: 'POST', body: JSON.stringify({ pack }) });
        await loadKnowledge(); await refreshAnalyticsOnly();
        toast(`Pack '${pack}': added ${r.added_count}, skipped ${r.skipped_count} existing.`);
      } catch (e) { toast(e.message); }
    }
    async function refreshAnalyticsOnly() {
      try {
        const a = await api('/api/analytics');
        document.getElementById('ov-docs').textContent = a.knowledge_docs;
      } catch {}
    }
    async function searchPapers() {
      const box = document.getElementById('paper-results'); box.innerHTML = '<p>Searching arXiv &amp; OpenAlex…</p>';
      try {
        const r = await api('/api/research/papers', { method: 'POST', body: JSON.stringify({ query: document.getElementById('paper-q').value, source: document.getElementById('paper-src').value }) });
        LAST_PAPERS = r.results || [];
        box.innerHTML = LAST_PAPERS.length
          ? LAST_PAPERS.map((p, idx) => `<div class="list-item"><div><a href="${esc(p.url)}" target="_blank" rel="noopener" style="color:var(--silver-light);font-weight:600;text-decoration:none;">${esc(p.title)}</a><div class="meta"><span class="badge violet" style="margin-right:6px;">${esc(p.source)}</span>${esc(p.year || '')} ${(p.authors||[]).length ? '· ' + esc(p.authors.join(', ')) : ''}<br/>${esc(p.snippet || '')}</div></div><button class="btn btn-outline btn-sm" onclick="savePaperToKb(${idx})">Save to KB</button></div>`).join('')
          : '<p>No papers found for that query.</p>';
      } catch (e) { box.innerHTML = `<p>${esc(e.message)}</p>`; }
    }
    async function savePaperToKb(idx) {
      const p = LAST_PAPERS[idx]; if (!p) return;
      try {
        const content = `# ${p.title}\n\nSource: ${p.source} (${p.year || 'n.d.'})\nAuthors: ${(p.authors||[]).join(', ')}\nURL: ${p.url}\n\n## Summary\n${p.snippet || ''}`;
        await api('/api/knowledge', { method: 'POST', body: JSON.stringify({ title: `${p.source.toUpperCase()}: ${p.title}`, source_type: 'research', content }) });
        await loadKnowledge(); toast('Paper saved to active workspace Knowledge Base.');
      } catch (e) { toast(e.message); }
    }
    let LAST_LIVE = [];
    function setLivePlaceholder() {
      const src = document.getElementById('live-src').value;
      const map = {
        hackernews: 'Optional title filter (leave blank for top stories)',
        europepmc: 'Search query (e.g., clinical AI workflow)',
        rss: 'Preset (hn, python, langchain) or public RSS/Atom URL',
        worldbank: 'COUNTRY INDICATOR (e.g., WLD NY.GDP.MKTP.CD or IND)',
        sec: 'Ticker or CIK (e.g., AAPL, MSFT, GOOGL, NVDA)',
      };
      document.getElementById('live-q').placeholder = map[src] || 'Query';
    }
    function quickLive(src, q) {
      document.getElementById('live-src').value = src;
      document.getElementById('live-q').value = q;
      setLivePlaceholder();
      fetchLiveData();
    }
    async function fetchLiveData() {
      const box = document.getElementById('live-results'); box.innerHTML = '<p>Fetching live public data…</p>';
      try {
        const r = await api('/api/research/live', { method: 'POST', body: JSON.stringify({ source: document.getElementById('live-src').value, query: document.getElementById('live-q').value }) });
        LAST_LIVE = r.results || [];
        box.innerHTML = LAST_LIVE.length
          ? LAST_LIVE.map((item, idx) => `<div class="list-item"><div><a href="${esc(item.url)}" target="_blank" rel="noopener" style="color:var(--silver-light);font-weight:600;text-decoration:none;">${esc(item.title)}</a><div class="meta"><span class="badge violet" style="margin-right:6px;">${esc(item.source)}</span>${esc(item.meta || '')}<br/>${esc(item.snippet || '')}</div></div><button class="btn btn-outline btn-sm" onclick="saveLiveToKb(${idx})">Save to KB</button></div>`).join('')
          : '<p>No items returned from that feed.</p>';
      } catch (e) { box.innerHTML = `<p>${esc(e.message)}</p>`; }
    }
    async function saveLiveToKb(idx) {
      const item = LAST_LIVE[idx]; if (!item) return;
      try {
        const content = `# ${item.title}\n\nSource: ${item.meta || item.source}\nURL: ${item.url}\n\n${item.snippet || ''}`;
        await api('/api/knowledge', { method: 'POST', body: JSON.stringify({ title: `${item.source.toUpperCase()}: ${item.title}`, source_type: 'live_data', content }) });
        await loadKnowledge(); toast('Saved live item to workspace Knowledge Base.');
      } catch (e) { toast(e.message); }
    }

    // ---- Persistent Memory (Restored 3-Column Tab) ----
    async function loadMemory() {
      try {
        const r = await api('/api/memory');
        document.getElementById('mem-raw').textContent = JSON.stringify(r, null, 2);
        const emailHtml = (r.email_memories || []).length ? r.email_memories.slice().reverse().map(m => `<div class="mem-entry">${esc(m)}</div>`).join('') : '<div class="mem-entry">No inbox notes recorded yet.</div>';
        const musicHtml = (r.music_profiles || []).length ? r.music_profiles.map(p => { const mem = (p.value && p.value.memory) || p.value || {}; const prefs = Array.isArray(mem.music_preferences) ? mem.music_preferences.join(', ') : JSON.stringify(mem); return `<div class="mem-entry"><strong>Customer #${esc(mem.customer_id || p.namespace?.[1] || '?')}</strong><br/>${esc(prefs)}</div>`; }).join('') : '<div class="mem-entry">Run Customer Operations to store a profile.</div>';
        const deepHtml = (r.deep_agent_memories || []).length ? r.deep_agent_memories.map(d => `<div class="mem-entry"><strong>${esc(d.key)}</strong><br/>${esc(JSON.stringify(d.value).slice(0,140))}</div>`).join('') : '<div class="mem-entry">Approve a Strategy &amp; Content write to store takeaways.</div>';
        document.getElementById('mem-cards').innerHTML = `<div class="mem-col"><h4>Executive Inbox Notes</h4>${emailHtml}</div><div class="mem-col"><h4>Customer Profiles</h4>${musicHtml}</div><div class="mem-col"><h4>Strategy Context Store</h4>${deepHtml}</div>`;
      } catch {}
    }
    function toggleMemRaw() { const el = document.getElementById('mem-raw'); el.style.display = el.style.display === 'none' ? 'block' : 'none'; }

    // ---- Control Center ----
    async function loadControlCenter() {
      try {
        const [a, ints, members, audits, ev, ws] = await Promise.all([
          api('/api/analytics'), api('/api/integrations'), api('/api/members'), api('/api/audit'), api('/api/evals/latest'), api('/api/workspaces'),
        ]);
        document.getElementById('cc-missions').textContent = a.total_missions;
        document.getElementById('cc-failed').textContent = `${a.failed_missions} failed`;
        document.getElementById('cc-tokens').textContent = a.est_tokens;
        document.getElementById('cc-cost').textContent = `$${a.est_cost_usd.toFixed(5)} est. cost`;
        document.getElementById('cc-lat').textContent = `${a.avg_duration_ms} ms`;
        document.getElementById('cc-ints').textContent = `${a.connected_integrations} / ${a.total_integrations}`;
        const curWs = (ws.workspaces || []).find(w => w.id === ACTIVE_WS);
        if (curWs?.model_policy) {
          document.getElementById('pol-provider').value = curWs.model_policy.primary_provider || 'auto';
          document.getElementById('pol-model').value = curWs.model_policy.primary_model || '';
          document.getElementById('pol-fallback').checked = !!curWs.model_policy.fallback_enabled;
          document.getElementById('pol-appr').checked = !!curWs.model_policy.require_approval_for_external;
        }
        document.getElementById('int-list').innerHTML = ints.integrations.map(i => `<div class="list-item"><div><strong>${esc(i.name)}</strong><div class="meta">${esc(i.category)} · ${esc(i.scopes.join(', '))}</div></div><div class="row"><span class="badge ${i.status==='connected'?'ok':'err'}">${esc(i.status)}</span><button class="btn btn-outline btn-sm" onclick="toggleInt('${esc(i.key)}','${i.status==='connected'?'revoked':'connected'}')">${i.status==='connected'?'Revoke':'Connect'}</button></div></div>`).join('');
        document.getElementById('mem-list').innerHTML = members.members.map(m => `<div class="list-item"><div><strong>${esc(m.name)}</strong><div class="meta">${esc(m.email)}</div></div><div class="row"><span class="badge violet">${esc(m.role)}</span><button class="btn btn-danger btn-sm" onclick="removeMember('${esc(m.id)}')">Remove</button></div></div>`).join('');
        document.getElementById('audit-list').innerHTML = audits.logs.map(l => `<div class="list-item"><div><strong>${esc(l.action)}</strong><div class="meta">${esc(l.actor)} (${esc(l.role)}) · ${esc(l.resource_type)} ${esc(l.resource_id)} · ${esc(l.created_at)}</div></div></div>`).join('') || '<p>No audit events yet.</p>';
        if (ev?.results) document.getElementById('cc-evals').innerHTML = ev.results.map(r => `<div class="list-item"><div><strong>${esc(r.id)} · ${esc(r.suite)}</strong><div class="meta">${esc(r.actual || (r.grounded?'Grounded':'Wired'))}</div></div><span class="badge ${r.score===1?'ok':''}">${r.score===null?'Ready':Math.round(r.score*100)+'%'}</span></div>`).join('');
      } catch (e) { toast(e.message); }
    }
    async function toggleInt(k, s) { try { await api(`/api/integrations/${k}`, { method: 'PATCH', body: JSON.stringify({ status: s }) }); await loadControlCenter(); toast(`Integration ${s}.`); } catch (e) { toast(e.message); } }
    async function saveModelPolicy() { try { await api('/api/workspaces/policy', { method: 'PATCH', body: JSON.stringify({ primary_provider: document.getElementById('pol-provider').value, primary_model: document.getElementById('pol-model').value, fallback_enabled: document.getElementById('pol-fallback').checked, require_approval_for_external: document.getElementById('pol-appr').checked }) }); toast('Model & oversight policy saved.'); } catch (e) { toast(e.message); } }
    async function addMember() { try { await api('/api/members', { method: 'POST', body: JSON.stringify({ name: document.getElementById('mem-name').value, email: document.getElementById('mem-email').value, role: document.getElementById('mem-role').value }) }); document.getElementById('mem-name').value=''; document.getElementById('mem-email').value=''; await loadControlCenter(); toast('Member saved.'); } catch (e) { toast(e.message); } }
    async function removeMember(id) { try { await api(`/api/members/${id}`, { method: 'DELETE' }); await loadControlCenter(); toast('Member removed.'); } catch (e) { toast(e.message); } }
    async function runEval(dry) { try { toast(dry ? 'Running offline wiring check…' : 'Running live evaluations…'); await api('/api/evals', { method: 'POST', body: JSON.stringify({ dry_run: dry }) }); await loadControlCenter(); await refreshAll(); toast('Evaluations updated.'); } catch (e) { toast(e.message); } }

    // ---- Phase 3 Market Validation ----
    let P3_CRITERIA = [];
    async function loadValidation() {
      try {
        const d = await api('/api/validation');
        P3_CRITERIA = d.criteria || [];
        const t = d.targets;
        document.getElementById('p3-iv-cnt').textContent = `${t.interviews_completed} / ${t.interviews_target}`;
        document.getElementById('p3-rec-cnt').textContent = `${t.recurring_problems} / ${t.recurring_target}`;
        document.getElementById('p3-rec-den').textContent = `${t.recurring_problems} of ${t.interviews_completed} completed`;
        document.getElementById('p3-proto-cnt').textContent = `${t.prototype_interest} / ${t.prototype_target}`;
        document.getElementById('p3-pilot-cnt').textContent = `${t.pilot_commitments} / ${t.pilot_target}`;
        document.getElementById('p3-lead-uc').textContent = `Use case: ${t.selected_use_case}`;
        const rb = document.getElementById('p3-rec-badge');
        rb.textContent = d.recommendation.toUpperCase();
        rb.className = `badge ${d.recommendation==='go'?'ok':(d.recommendation==='revise'?'violet':'warn')}`;
        document.getElementById('p3-rec-reason').textContent = d.recommendation_reason;

        document.getElementById('p3-segments').innerHTML = (d.segments || []).map(s =>
          `<div class="kpi" style="padding:12px 14px;"><div class="kpi-lbl">${esc(s.label)}</div><div class="kpi-val" style="font-size:20px;min-height:26px;">${s.count} / ${s.target}</div></div>`
        ).join('');

        document.getElementById('p3-interviews-list').innerHTML = d.interviews.length
          ? d.interviews.map(iv => `<div class="list-item"><div><strong>${esc(iv.id)} · ${esc(iv.role)} (${esc(iv.segment)})</strong><div class="meta">${esc(iv.interview_date)} · ${esc(iv.org_type)}<br/>${esc(iv.problem_words || iv.recent_example || '')}<br/>${iv.recurring_problem?'<span class="badge ok">Recurring</span> ':''}${iv.prototype_interest?'<span class="badge violet">Prototype</span> ':''}${iv.pilot_commitment?'<span class="badge warn">Pilot</span>':''}</div></div><button class="btn btn-danger btn-sm" onclick="p3DeleteInterview('${esc(iv.id)}')">Delete</button></div>`).join('')
          : '<p>No real customer interviews logged yet (0 / 20).</p>';

        document.getElementById('p3-hypotheses').innerHTML = d.hypotheses.map(h => `
          <div class="list-item" style="flex-direction:column;">
            <div class="row" style="width:100%;justify-content:space-between;">
              <strong>${esc(h.id)}</strong>
              <select id="hyp-st-${esc(h.id)}" style="width:130px;padding:4px 8px;font-size:12px;">
                <option value="pending" ${h.status==='pending'?'selected':''}>pending</option>
                <option value="supporting" ${h.status==='supporting'?'selected':''}>supporting</option>
                <option value="mixed" ${h.status==='mixed'?'selected':''}>mixed</option>
                <option value="refuted" ${h.status==='refuted'?'selected':''}>refuted</option>
              </select>
            </div>
            <div class="meta">${esc(h.statement)}</div>
            <input id="hyp-note-${esc(h.id)}" value="${esc(h.evidence_notes)}" placeholder="Evidence notes (cite interview IDs)..." style="margin-top:6px;" />
            <button class="btn btn-outline btn-sm" style="margin-top:6px;" onclick="p3SaveHypothesis('${esc(h.id)}')">Save ${esc(h.id)}</button>
          </div>`).join('');

        document.getElementById('p3-opportunities').innerHTML = d.opportunities.map(o => `
          <div class="list-item" style="flex-direction:column;">
            <div class="row" style="width:100%;justify-content:space-between;">
              <strong>${esc(o.label)}</strong>
              <span class="badge ${o.weighted_total!=null?'violet':''}">${o.weighted_total!=null ? o.weighted_total + '%' : 'Unscored'}</span>
            </div>
            <div class="grid-2" style="width:100%;margin-top:6px;gap:6px;">
              ${P3_CRITERIA.map(c => `<label style="font-size:11px;color:var(--text-muted);display:flex;justify-content:space-between;align-items:center;gap:6px;">${esc(c.label)} (${Math.round(c.weight*100)}%)<input type="number" min="1" max="5" id="opp-${esc(o.key)}-${esc(c.key)}" value="${o.scores?.[c.key] ?? ''}" placeholder="1-5" style="width:58px;padding:4px 6px;font-size:12px;" /></label>`).join('')}
            </div>
            <input id="opp-note-${esc(o.key)}" value="${esc(o.notes)}" placeholder="Evidence notes..." style="margin-top:6px;" />
            <button class="btn btn-outline btn-sm" style="margin-top:6px;" onclick="p3SaveOpp('${esc(o.key)}')">Compute &amp; Save</button>
          </div>`).join('');

        document.getElementById('p3-pilots-list').innerHTML = d.pilots.length
          ? d.pilots.map(p => `<div class="list-item"><div><strong>${esc(p.id)} · ${esc(p.org_participant)}</strong><div class="meta">${esc(p.problem)} · ${esc(p.paid_status)} · ${esc(p.next_action_date)}</div></div></div>`).join('')
          : '<p>No pilot commitments logged yet.</p>';

        document.getElementById('p3-checklist').innerHTML = d.checklist.map(c =>
          `<label style="display:flex;gap:8px;align-items:flex-start;padding:7px 0;border-bottom:1px solid var(--border);font-size:13px;cursor:pointer;color:var(--text-secondary);"><input type="checkbox" style="width:auto;margin-top:3px;" ${c.completed?'checked':''} onchange="p3ToggleCheck('${esc(c.item_id)}', this.checked)" /><span>${esc(c.label)}</span></label>`
        ).join('');

        document.getElementById('p3-guide-body').innerHTML =
          `<p><strong>Opening:</strong> ${esc(d.guide.opening)}</p>` +
          `<p><strong>Neutral Concept (after workflow discussion):</strong> ${esc(d.guide.neutral_concept)}</p>` +
          `<ol style="padding-left:18px;">${d.guide.questions.map(q => `<li>${esc(q)}</li>`).join('')}</ol>`;
      } catch (e) { toast(e.message); }
    }

    async function p3SaveInterview() {
      try {
        await api('/api/validation/interviews', {
          method: 'POST',
          body: JSON.stringify({
            segment: document.getElementById('p3-seg').value,
            interview_date: document.getElementById('p3-date').value,
            role: document.getElementById('p3-role').value,
            org_type: document.getElementById('p3-org').value,
            consent_obtained: document.getElementById('p3-consent').checked,
            problem_words: document.getElementById('p3-prob').value,
            recent_example: document.getElementById('p3-ex').value,
            frequency: document.getElementById('p3-freq').value,
            current_tools: document.getElementById('p3-tools').value,
            time_cost_impact: document.getElementById('p3-impact').value,
            failure_points: document.getElementById('p3-fail').value,
            required_integrations: document.getElementById('p3-int').value,
            security_needs: document.getElementById('p3-sec').value,
            concept_reaction: document.getElementById('p3-react').value,
            main_objections: document.getElementById('p3-obj').value,
            willing_to_test: document.getElementById('p3-wtt').value,
            willing_to_pay: document.getElementById('p3-wtp').value,
            next_step: document.getElementById('p3-next').value,
            interpretation: document.getElementById('p3-interp').value,
            recurring_problem: document.getElementById('p3-f-rec').checked,
            prototype_interest: document.getElementById('p3-f-proto').checked,
            pilot_commitment: document.getElementById('p3-f-pilot').checked,
          }),
        });
        ['p3-role','p3-org','p3-prob','p3-ex','p3-freq','p3-tools','p3-impact','p3-fail','p3-int','p3-sec','p3-react','p3-obj','p3-wtt','p3-wtp','p3-next','p3-interp'].forEach(id => { document.getElementById(id).value = ''; });
        ['p3-consent','p3-f-rec','p3-f-proto','p3-f-pilot'].forEach(id => { document.getElementById(id).checked = false; });
        await loadValidation(); toast('Interview record saved.');
      } catch (e) { toast(e.message); }
    }
    async function p3DeleteInterview(id) { try { await api(`/api/validation/interviews/${id}`, { method: 'DELETE' }); await loadValidation(); toast('Interview deleted.'); } catch (e) { toast(e.message); } }
    async function p3SaveHypothesis(hid) { try { await api(`/api/validation/hypotheses/${hid}`, { method: 'PATCH', body: JSON.stringify({ status: document.getElementById(`hyp-st-${hid}`).value, evidence_notes: document.getElementById(`hyp-note-${hid}`).value }) }); await loadValidation(); toast(`${hid} updated.`); } catch (e) { toast(e.message); } }
    async function p3SaveOpp(key) {
      const scores = {};
      P3_CRITERIA.forEach(c => { const v = document.getElementById(`opp-${key}-${c.key}`)?.value; if (v !== '') scores[c.key] = Number(v); });
      try { await api(`/api/validation/opportunities/${key}`, { method: 'PATCH', body: JSON.stringify({ scores, notes: document.getElementById(`opp-note-${key}`).value }) }); await loadValidation(); toast('Opportunity weighted score updated.'); } catch (e) { toast(e.message); }
    }
    async function p3ExportReport(fmt) {
      try {
        const resp = await fetch(`/api/validation/decision-report?format=${encodeURIComponent(fmt)}`, { headers: apiHeaders() });
        if (!resp.ok) { const err = await resp.json().catch(() => ({ error: 'Export failed' })); throw new Error(err.error || 'Export failed'); }
        const blob = await resp.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = fmt === 'json' ? 'krichvora-phase3-decision-report.json' : 'krichvora-phase3-decision-report.md';
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        toast(`Decision report (.${fmt}) exported.`);
      } catch (e) { toast(e.message); }
    }
    async function p3SavePilot() {
      try {
        await api('/api/validation/pilots', {
          method: 'POST',
          body: JSON.stringify({
            org_participant: document.getElementById('pl-org').value,
            segment_role: document.getElementById('pl-role').value,
            problem: document.getElementById('pl-prob').value,
            existing_workflow: document.getElementById('pl-exist').value,
            proposed_workflow: document.getElementById('pl-prop').value,
            baseline_metrics: document.getElementById('pl-base').value,
            required_integrations: document.getElementById('pl-int').value,
            success_metric: document.getElementById('pl-metric').value,
            duration: document.getElementById('pl-dur').value,
            approval_points: document.getElementById('pl-appr').value,
            data_consent: document.getElementById('pl-consent').value,
            paid_status: document.getElementById('pl-paid').value,
            owner_decision_maker: document.getElementById('pl-owner').value,
            next_action_date: document.getElementById('pl-next').value,
          }),
        });
        ['pl-org','pl-role','pl-prob','pl-exist','pl-prop','pl-base','pl-int','pl-metric','pl-dur','pl-appr','pl-consent','pl-owner','pl-next'].forEach(id => { document.getElementById(id).value = ''; });
        document.getElementById('pl-paid').value = 'discussion';
        await loadValidation(); toast('Pilot record added.');
      } catch (e) { toast(e.message); }
    }
    async function p3ToggleCheck(id, completed) { try { await api(`/api/validation/checklist/${id}`, { method: 'PATCH', body: JSON.stringify({ completed }) }); await loadValidation(); } catch (e) { toast(e.message); } }

    bootstrap();
  </script>
</body>
</html>
"""
