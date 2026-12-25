"""KRICHVORA — AI Workforce Platform UI (Redesign Complete: Access + Structure + Screens).

Minimal, calm, plain-English workspace interface:
  - Signed-out gate: landing copy + Sign in / Register only
  - App shell: topbar (logo, full-name workspace switcher, "?" help, user menu)
    and left sidebar (Home, New Task, Teams, Knowledge, History, Settings)
  - Screens: Home, New Task (stepper + side-by-side result/Copy/Export + approvals),
    Teams (+ Create agent modal), Knowledge (searchable list + Add document modal),
    History (status/date/result viewer), role-gated Settings (Members, Integrations,
    Model policy, Memory, Audit log)
  - Zero backend changes, strict auth respected, confirm modal before Remove/Delete/Revoke
"""

INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>KRICHVORA — AI Workforce Platform</title>
  <meta name="description" content="Describe a task, watch agents work, approve important steps, and get the result." />
  <link rel="icon" type="image/svg+xml" href="/brand/krichvora-mark-dark.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      color-scheme: dark;
      --bg: #0b0d12;
      --surface: #12151e;
      --surface-2: #181c28;
      --surface-hover: #1f2433;
      --input-bg: #0e1118;
      --border: rgba(226, 232, 240, 0.12);
      --border-strong: rgba(226, 232, 240, 0.24);
      --text: #f3f4f6;
      --text-2: #cbd5e1;
      --text-muted: #9aa4b2;
      --accent: #7c3aed;
      --accent-hover: #8b5cf6;
      --accent-soft: rgba(124, 58, 237, 0.16);
      --accent-border: rgba(139, 92, 246, 0.44);
      --accent-text: #c4b5fd;
      --ok: #4ade80;
      --ok-bg: rgba(22, 163, 74, 0.14);
      --ok-border: rgba(74, 222, 128, 0.34);
      --warn: #fbbf24;
      --warn-bg: rgba(217, 119, 6, 0.15);
      --warn-border: rgba(251, 191, 36, 0.38);
      --err: #fca5a5;
      --err-bg: rgba(220, 38, 38, 0.16);
      --err-border: rgba(248, 113, 113, 0.44);
      --radius: 12px;
      --radius-sm: 8px;
      --sidebar-w: 224px;
      --topbar-h: 58px;
      --s1: 4px; --s2: 8px; --s3: 12px; --s4: 16px; --s5: 20px; --s6: 24px; --s8: 32px;
    }

    *, *::before, *::after { box-sizing: border-box; }
    html, body {
      margin: 0;
      min-height: 100vh;
      background: var(--bg);
      color: var(--text);
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      font-size: 14px;
      line-height: 1.5;
      overflow-x: hidden;
      -webkit-font-smoothing: antialiased;
    }
    :focus-visible { outline: 2px solid var(--accent-hover); outline-offset: 2px; }

    .brand { display: inline-flex; align-items: center; gap: 9px; text-decoration: none; color: var(--text); flex-shrink: 0; }
    .brand-name { font-size: 14.5px; font-weight: 600; letter-spacing: 0.18em; text-transform: uppercase; color: var(--text); }

    /* ---------------- Buttons & Inputs ---------------- */
    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 7px;
      border-radius: var(--radius-sm); border: 1px solid transparent;
      padding: 9px 15px; min-height: 40px; font-family: inherit;
      font-size: 13.5px; font-weight: 500; cursor: pointer; text-decoration: none;
      white-space: nowrap; transition: background-color 0.15s, border-color 0.15s, color 0.15s;
    }
    .btn:disabled { opacity: 0.55; cursor: not-allowed; }
    .btn-block { width: 100%; }
    .btn-sm { padding: 6px 11px; min-height: 34px; font-size: 12.5px; }
    .btn-primary { background: var(--accent); color: #ffffff; }
    .btn-primary:hover:not(:disabled) { background: var(--accent-hover); }
    .btn-secondary { background: transparent; color: var(--text); border-color: var(--border-strong); }
    .btn-secondary:hover:not(:disabled) { background: var(--surface-2); }
    .btn-ghost { background: transparent; color: var(--text-2); padding: 6px 10px; min-height: 34px; }
    .btn-ghost:hover:not(:disabled) { background: var(--surface-2); color: var(--text); }
    .btn-danger { background: var(--err-bg); color: var(--err); border-color: var(--err-border); }
    .btn-danger:hover:not(:disabled) { background: rgba(220, 38, 38, 0.28); }
    .icon-btn {
      display: inline-flex; align-items: center; justify-content: center;
      width: 36px; height: 36px; border-radius: var(--radius-sm);
      border: 1px solid var(--border); background: var(--surface-2); color: var(--text-2);
      font-family: inherit; font-size: 15px; font-weight: 600; cursor: pointer; flex-shrink: 0;
    }
    .icon-btn:hover { background: var(--surface-hover); color: var(--text); border-color: var(--border-strong); }
    .icon-btn[aria-expanded="true"] { border-color: var(--accent-border); color: var(--accent-text); background: var(--accent-soft); }

    .field { display: flex; flex-direction: column; gap: 6px; margin-bottom: var(--s4); }
    .field label { font-size: 13px; font-weight: 500; color: var(--text-2); }
    .field input, .field textarea, .field select {
      width: 100%; background: var(--input-bg); color: var(--text);
      border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
      padding: 10px 12px; font-family: inherit; font-size: 14px; min-height: 42px;
      transition: border-color 0.15s, box-shadow 0.15s;
    }
    .field textarea { min-height: 112px; resize: vertical; line-height: 1.5; }
    .field input::placeholder, .field textarea::placeholder { color: #8792a2; }
    .field input:focus, .field textarea:focus, .field select:focus {
      outline: 2px solid var(--accent-hover); outline-offset: 0;
      border-color: var(--accent-hover); box-shadow: 0 0 0 4px rgba(139, 92, 246, 0.22);
    }
    .field input[type="file"] { padding: 7px 10px; font-size: 13px; color: var(--text-muted); cursor: pointer; }
    .field input[type="file"]::file-selector-button {
      background: var(--surface-2); color: var(--text); border: 1px solid var(--border-strong);
      border-radius: 6px; padding: 5px 10px; margin-right: 10px; font-family: inherit; font-size: 12.5px; cursor: pointer;
    }
    .field-hint { font-size: 12px; color: var(--text-muted); }
    .check-label { display: flex; align-items: flex-start; gap: 9px; font-size: 13.5px; color: var(--text-2); cursor: pointer; margin-bottom: var(--s3); }
    .check-label input[type="checkbox"] { width: 17px; height: 17px; min-height: 17px; margin: 2px 0 0; accent-color: var(--accent); flex-shrink: 0; }

    .row { display: flex; align-items: center; gap: var(--s2); flex-wrap: wrap; }
    .row-between { display: flex; align-items: center; justify-content: space-between; gap: var(--s3); flex-wrap: wrap; }
    .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: var(--s4); }
    .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--s4); }

    .card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: var(--s5); width: 100%; }
    .card-title { margin: 0 0 var(--s1); font-size: 18px; font-weight: 600; color: var(--text); }
    .card-sub { margin: 0 0 var(--s4); font-size: 13.5px; color: var(--text-muted); }

    .badge {
      display: inline-flex; align-items: center; padding: 3px 9px; border-radius: 999px;
      font-size: 12px; font-weight: 500; background: var(--surface-2); border: 1px solid var(--border);
      color: var(--text-2); white-space: nowrap;
    }
    .badge-accent { background: var(--accent-soft); border-color: var(--accent-border); color: var(--accent-text); }
    .badge-ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .badge-warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .badge-err { background: var(--err-bg); border-color: var(--err-border); color: var(--err); }

    .alert { border-radius: var(--radius-sm); padding: 10px 12px; font-size: 13px; line-height: 1.45; margin-bottom: var(--s4); border: 1px solid transparent; }
    .alert-error { background: var(--err-bg); border-color: var(--err-border); color: var(--err); }
    .alert-warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .alert-ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }

    /* ---------------- Access Screen ---------------- */
    .access-page {
      min-height: 100vh; width: 100%; display: flex; flex-direction: column;
      align-items: center; justify-content: center; padding: var(--s6) var(--s4);
      background: radial-gradient(ellipse 60% 45% at 50% 0%, rgba(124, 58, 237, 0.13), transparent 72%), var(--bg);
    }
    .access-layout { width: 100%; max-width: 920px; display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); gap: var(--s8); align-items: center; }
    .landing-copy { display: flex; flex-direction: column; gap: var(--s4); }
    .landing-copy h1 { margin: 0; font-size: clamp(28px, 4vw, 40px); line-height: 1.12; letter-spacing: -0.025em; font-weight: 600; }
    .landing-copy p { margin: 0; font-size: 15px; line-height: 1.6; color: var(--text-2); max-width: 440px; }
    .landing-points { list-style: none; margin: var(--s2) 0 0; padding: 0; display: flex; flex-direction: column; gap: var(--s2); }
    .landing-points li { display: flex; align-items: flex-start; gap: 10px; font-size: 13.5px; color: var(--text-2); }
    .point-dot { width: 6px; height: 6px; border-radius: 999px; background: var(--accent-hover); flex-shrink: 0; margin-top: 7px; }
    .seg-tabs { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; padding: 4px; background: var(--input-bg); border: 1px solid var(--border); border-radius: var(--radius-sm); margin-bottom: var(--s5); }
    .seg-tab { border: none; border-radius: 6px; padding: 8px 12px; font-family: inherit; font-size: 13.5px; font-weight: 500; color: var(--text-muted); background: transparent; cursor: pointer; }
    .seg-tab:hover { color: var(--text); }
    .seg-tab[aria-selected="true"] { background: var(--surface-2); color: var(--text); }

    .loading-card { text-align: center; display: flex; flex-direction: column; align-items: center; gap: var(--s3); color: var(--text-2); font-size: 14px; padding: var(--s8) var(--s4); }
    .spinner { width: 22px; height: 22px; border-radius: 999px; border: 2.5px solid var(--border-strong); border-top-color: var(--accent-hover); animation: spin 0.8s linear infinite; }
    @keyframes spin { to { transform: rotate(360deg); } }

    /* ---------------- App Shell ---------------- */
    .app-shell { min-height: 100vh; width: 100%; max-width: 100%; min-width: 0; display: flex; flex-direction: column; background: var(--bg); overflow-x: hidden; }
    .topbar {
      position: sticky; top: 0; z-index: 30; min-height: var(--topbar-h); width: 100%; max-width: 100%;
      background: var(--surface); border-bottom: 1px solid var(--border);
      padding: 8px var(--s4); display: flex; align-items: center; justify-content: space-between;
      gap: var(--s3); flex-wrap: wrap;
    }
    .topbar-left { display: flex; align-items: center; gap: var(--s3); min-width: 0; flex: 1 1 auto; flex-wrap: wrap; }
    .topbar-right { display: flex; align-items: center; gap: var(--s2); flex-shrink: 0; }
    .mobile-menu-btn { display: none; }
    .ws-menu-wrap { max-width: 100%; min-width: 0; }

    .menu-wrap { position: relative; max-width: 100%; }
    .menu-trigger {
      display: inline-flex; align-items: center; gap: 8px;
      background: var(--surface-2); border: 1px solid var(--border-strong); color: var(--text);
      border-radius: var(--radius-sm); padding: 7px 11px; min-height: 36px;
      font-family: inherit; font-size: 13px; font-weight: 500; cursor: pointer;
      max-width: 100%; text-align: left; white-space: normal; line-height: 1.25;
    }
    .menu-trigger:hover { background: var(--surface-hover); }
    .menu-caret { color: var(--text-muted); font-size: 11px; flex-shrink: 0; }
    .menu-popover {
      position: absolute; top: calc(100% + 6px); left: 0; min-width: 250px; max-width: min(360px, 92vw);
      background: var(--surface); border: 1px solid var(--border-strong); border-radius: var(--radius);
      padding: 6px; z-index: 45; box-shadow: 0 16px 40px rgba(0, 0, 0, 0.55);
    }
    .menu-popover.align-right { left: auto; right: 0; }
    .menu-item {
      width: 100%; border: none; background: transparent; color: var(--text); border-radius: 7px;
      padding: 9px 10px; font-family: inherit; font-size: 13px; text-align: left; cursor: pointer;
      display: flex; align-items: center; justify-content: space-between; gap: 8px; white-space: normal; line-height: 1.3;
    }
    .menu-item:hover { background: var(--surface-2); }
    .menu-item.active { background: var(--accent-soft); color: var(--accent-text); }
    .menu-item.danger { color: var(--err); }
    .menu-sep { height: 1px; background: var(--border); margin: 5px 4px; }
    .menu-header { padding: 8px 10px 6px; }
    .menu-header strong { display: block; font-size: 13.5px; color: var(--text); }
    .menu-header > span { display: block; font-size: 12px; color: var(--text-muted); overflow-wrap: break-word; }

    .shell-body { flex: 1; display: flex; width: 100%; max-width: 100%; min-width: 0; min-height: calc(100vh - var(--topbar-h)); position: relative; }
    .sidebar {
      width: var(--sidebar-w); flex-shrink: 0; background: var(--surface);
      border-right: 1px solid var(--border); padding: var(--s4) var(--s3);
      display: flex; flex-direction: column; gap: 4px;
    }
    .sidebar-mobile-head { display: none; align-items: center; justify-content: space-between; padding: 0 4px var(--s3); margin-bottom: var(--s2); border-bottom: 1px solid var(--border); }
    .nav-link {
      width: 100%; display: flex; align-items: center; gap: 10px; padding: 10px 12px;
      border-radius: var(--radius-sm); border: none; background: transparent;
      color: var(--text-2); font-family: inherit; font-size: 14px; font-weight: 500;
      cursor: pointer; text-align: left; position: relative; transition: background-color 0.14s, color 0.14s;
    }
    .nav-link:hover { background: var(--surface-2); color: var(--text); }
    .nav-link[aria-current="page"] { background: var(--accent-soft); color: var(--text); }
    .nav-link[aria-current="page"]::before {
      content: ''; position: absolute; left: 0; top: 8px; bottom: 8px;
      width: 3px; border-radius: 0 3px 3px 0; background: var(--accent-hover);
    }
    .nav-icon { width: 18px; text-align: center; color: var(--text-muted); font-size: 14px; flex-shrink: 0; }
    .nav-link[aria-current="page"] .nav-icon { color: var(--accent-text); }
    .sidebar-backdrop { position: fixed; inset: 0; background: rgba(0, 0, 0, 0.56); z-index: 34; }

    .main-area { flex: 1; min-width: 0; max-width: 1180px; width: 100%; padding: var(--s6) var(--s6) var(--s8); margin: 0 auto; overflow-wrap: break-word; }
    .page-head { display: flex; align-items: flex-start; justify-content: space-between; gap: var(--s4); margin-bottom: var(--s5); flex-wrap: wrap; max-width: 100%; min-width: 0; }
    .page-head > div { min-width: 0; max-width: 100%; }
    .page-head h1 { margin: 0 0 4px; font-size: 26px; font-weight: 600; letter-spacing: -0.02em; color: var(--text); }
    .page-head p { margin: 0; font-size: 14px; color: var(--text-muted); max-width: 620px; overflow-wrap: break-word; }
    .section-gap { margin-top: var(--s6); max-width: 100%; min-width: 0; }
    .section-title { margin: 0 0 var(--s3); font-size: 16px; font-weight: 600; color: var(--text); }

    /* Home */
    .home-task-box { background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: var(--s5); width: 100%; max-width: 100%; min-width: 0; }
    .home-task-row { display: flex; gap: var(--s3); align-items: stretch; width: 100%; max-width: 100%; min-width: 0; }
    .home-task-row input {
      flex: 1; min-width: 0; width: 100%; max-width: 100%; background: var(--input-bg); color: var(--text);
      border: 1px solid var(--border-strong); border-radius: var(--radius-sm);
      padding: 12px 14px; font-family: inherit; font-size: 14.5px; min-height: 46px;
    }
    .home-task-row input::placeholder { color: #8792a2; }
    .home-task-row input:focus { outline: 2px solid var(--accent-hover); border-color: var(--accent-hover); box-shadow: 0 0 0 4px rgba(139, 92, 246, 0.22); }
    .chips { display: flex; flex-wrap: wrap; gap: var(--s2); margin-top: var(--s3); width: 100%; max-width: 100%; min-width: 0; }
    .chip {
      background: var(--surface-2); color: var(--text-2); border: 1px solid var(--border);
      border-radius: 12px; padding: 7px 12px; font-family: inherit; font-size: 12.5px; line-height: 1.35;
      cursor: pointer; transition: border-color 0.14s, color 0.14s; text-align: left;
      max-width: 100%; white-space: normal; word-break: break-word;
    }
    .chip:hover { border-color: var(--accent-border); color: var(--text); }

    /* Lists & Cards */
    .list { display: flex; flex-direction: column; gap: var(--s2); }
    .list-row {
      display: flex; align-items: center; justify-content: space-between; gap: var(--s3);
      padding: 14px 16px; background: var(--surface); border: 1px solid var(--border);
      border-radius: var(--radius); flex-wrap: wrap;
    }
    .list-row-main { min-width: 0; flex: 1 1 200px; }
    .list-row-title { font-size: 14px; font-weight: 600; color: var(--text); overflow-wrap: break-word; }
    .list-row-meta { font-size: 12.5px; color: var(--text-muted); margin-top: 2px; overflow-wrap: break-word; }
    .list-row-actions { display: flex; align-items: center; gap: var(--s2); flex-shrink: 0; flex-wrap: wrap; }

    .team-card {
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      padding: var(--s5); display: flex; flex-direction: column; gap: var(--s3); height: 100%;
    }
    .team-card h2 { margin: 0; font-size: 16px; font-weight: 600; color: var(--text); }
    .team-card p { margin: 0; font-size: 13.5px; color: var(--text-muted); flex: 1; line-height: 1.5; }

    /* New Task Split */
    .task-layout { display: grid; grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.05fr); gap: var(--s5); align-items: start; }
    details.advanced {
      margin-bottom: var(--s4); border: 1px solid var(--border); border-radius: var(--radius-sm);
      padding: 10px 12px; background: var(--input-bg);
    }
    details.advanced summary { cursor: pointer; font-size: 13px; font-weight: 500; color: var(--text-2); list-style-position: inside; }
    details.advanced[open] summary { margin-bottom: var(--s3); }

    /* Simple Stepper */
    .stepper {
      display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px;
      margin-bottom: var(--s4);
    }
    .step-node {
      display: flex; flex-direction: column; align-items: center; gap: 5px; text-align: center;
      font-size: 12px; color: var(--text-muted);
    }
    .step-circle {
      width: 26px; height: 26px; border-radius: 999px; border: 1.5px solid var(--border-strong);
      background: var(--input-bg); display: inline-flex; align-items: center; justify-content: center;
      font-size: 11.5px; font-weight: 600; color: var(--text-muted);
    }
    .step-node.active { color: var(--accent-text); }
    .step-node.active .step-circle { border-color: var(--accent-hover); background: var(--accent-soft); color: var(--accent-text); }
    .step-node.done { color: var(--ok); }
    .step-node.done .step-circle { border-color: var(--ok-border); background: var(--ok-bg); color: var(--ok); }
    .step-node.warn { color: var(--warn); }
    .step-node.warn .step-circle { border-color: var(--warn-border); background: var(--warn-bg); color: var(--warn); }
    .step-node.err { color: var(--err); }
    .step-node.err .step-circle { border-color: var(--err-border); background: var(--err-bg); color: var(--err); }

    /* Result Canvas */
    .result-box {
      background: var(--input-bg); border: 1px solid var(--border); border-radius: var(--radius-sm);
      padding: var(--s4); min-height: 220px; font-size: 14px; line-height: 1.65;
      color: var(--text-2); overflow-wrap: break-word;
    }
    .result-box p { margin: 0 0 10px; }
    .result-box p:last-child { margin-bottom: 0; }
    .result-box h1, .result-box h2, .result-box h3 { color: var(--text); margin: 14px 0 6px; font-weight: 600; line-height: 1.3; }
    .result-box h1 { font-size: 19px; } .result-box h2 { font-size: 16px; } .result-box h3 { font-size: 14.5px; }
    .result-box ul, .result-box ol { margin: 6px 0 12px; padding-left: 20px; }
    .result-box li { margin: 3px 0; }
    .result-box code { background: var(--surface-2); border: 1px solid var(--border); border-radius: 5px; padding: 1px 5px; font-size: 12.5px; color: var(--text); }
    .result-box pre { background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 12px; overflow-x: auto; font-size: 12.5px; }
    .result-box a { color: var(--accent-text); text-decoration: underline; }
    .result-box .md-hr { border: none; border-top: 1px solid var(--border); margin: 14px 0; }
    .menu-popover.pop-up { top: auto; bottom: calc(100% + 6px); }

    .approval-card {
      background: var(--warn-bg); border: 1px solid var(--warn-border);
      border-radius: var(--radius-sm); padding: var(--s4); margin-bottom: var(--s4);
    }
    .approval-card h3 { margin: 0 0 4px; font-size: 14.5px; color: var(--warn); }
    .approval-card p { margin: 0 0 var(--s3); font-size: 13px; color: var(--text); }

    /* Sub-tabs */
    .subtabs { display: flex; flex-wrap: wrap; gap: 4px; border-bottom: 1px solid var(--border); margin-bottom: var(--s5); padding-bottom: 1px; }
    .subtab {
      border: none; background: transparent; color: var(--text-muted); font-family: inherit;
      font-size: 13.5px; font-weight: 500; padding: 10px 14px; border-bottom: 2px solid transparent;
      cursor: pointer; white-space: nowrap;
    }
    .subtab:hover { color: var(--text); }
    .subtab[aria-selected="true"] { color: var(--text); border-bottom-color: var(--accent-hover); }

    /* Empty / Search Bar */
    .empty-state {
      text-align: center; padding: var(--s8) var(--s5); background: var(--surface);
      border: 1px dashed var(--border-strong); border-radius: var(--radius); color: var(--text-2);
    }
    .empty-state h2, .empty-state h3 { margin: 0 0 6px; font-size: 16px; font-weight: 600; color: var(--text); }
    .empty-state p { margin: 0 auto; font-size: 13.5px; color: var(--text-muted); max-width: 440px; }
    .search-bar { display: flex; gap: var(--s2); margin-bottom: var(--s4); flex-wrap: wrap; width: 100%; max-width: 100%; min-width: 0; }
    .search-bar input {
      flex: 1 1 200px; min-width: 0; max-width: 100%; background: var(--input-bg); color: var(--text); border: 1px solid var(--border-strong);
      border-radius: var(--radius-sm); padding: 9px 12px; font-family: inherit; font-size: 14px; min-height: 40px;
    }
    .search-bar input::placeholder { color: #8792a2; }

    /* History Table */
    .table-wrap {
      background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius);
      overflow-x: auto; max-width: 100%; scrollbar-color: #3a4152 #12151e; scrollbar-width: thin;
    }
    .table-wrap::-webkit-scrollbar { height: 8px; }
    .table-wrap::-webkit-scrollbar-track { background: #12151e; border-radius: 0 0 var(--radius) var(--radius); }
    .table-wrap::-webkit-scrollbar-thumb { background: #3a4152; border-radius: 999px; }
    .table-wrap::-webkit-scrollbar-thumb:hover { background: #4f5870; }
    table { width: 100%; border-collapse: collapse; min-width: 520px; }
    th, td { text-align: left; padding: 12px 16px; border-bottom: 1px solid var(--border); font-size: 13.5px; }
    th { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); background: var(--surface-2); }
    tr:last-child td { border-bottom: none; }
    td.title-cell { font-weight: 500; color: var(--text); max-width: 340px; overflow-wrap: break-word; }

    /* Help Drawer & Modals */
    .help-drawer {
      position: fixed; top: 0; right: 0; bottom: 0; width: min(360px, 94vw);
      background: var(--surface); border-left: 1px solid var(--border-strong); padding: var(--s5);
      display: flex; flex-direction: column; gap: var(--s4); z-index: 50; overflow-y: auto;
      box-shadow: -12px 0 36px rgba(0, 0, 0, 0.5);
    }
    .help-head { display: flex; align-items: center; justify-content: space-between; gap: var(--s2); padding-bottom: var(--s3); border-bottom: 1px solid var(--border); }
    .help-head h2 { margin: 0; font-size: 16px; font-weight: 600; }
    .help-drawer p { margin: 0; font-size: 13.5px; color: var(--text-2); line-height: 1.55; }
    .help-list { margin: 0; padding-left: 18px; color: var(--text-2); font-size: 13px; line-height: 1.6; }

    .modal-backdrop { position: fixed; inset: 0; background: rgba(0, 0, 0, 0.7); z-index: 60; display: flex; align-items: center; justify-content: center; padding: var(--s4); overflow-y: auto; }
    .modal { width: 100%; max-width: 520px; background: var(--surface); border: 1px solid var(--border-strong); border-radius: 14px; padding: var(--s6); box-shadow: 0 24px 60px rgba(0, 0, 0, 0.62); max-height: 92vh; overflow-y: auto; }
    .modal.modal-wide { max-width: 720px; }
    .modal h2 { margin: 0 0 6px; font-size: 18px; font-weight: 600; }
    .modal > p { margin: 0 0 var(--s4); font-size: 13.5px; color: var(--text-muted); }
    .modal-actions { display: flex; justify-content: flex-end; gap: var(--s2); margin-top: var(--s5); flex-wrap: wrap; }

    .toast {
      position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%); z-index: 70;
      background: var(--surface-2); border: 1px solid var(--border-strong); color: var(--text);
      padding: 10px 16px; border-radius: 10px; font-size: 13px; box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55); max-width: 92vw;
    }

    .site-footer {
      width: 100%; border-top: 1px solid var(--border); padding: 14px var(--s4);
      display: flex; align-items: center; justify-content: center; gap: 8px 18px;
      flex-wrap: wrap; font-size: 12.5px; color: var(--text-muted); background: var(--bg);
    }
    .access-footer { margin-top: var(--s8); border-top: 1px solid var(--border); max-width: 920px; padding-left: 0; padding-right: 0; background: transparent; }
    .site-footer a { color: var(--text-2); text-decoration: none; }
    .site-footer a:hover { color: var(--text); text-decoration: underline; }

    /* ---------------- Responsive ---------------- */
    @media (max-width: 960px) {
      .task-layout { grid-template-columns: 1fr; }
      .grid-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 820px) {
      .access-layout { grid-template-columns: 1fr; max-width: 440px; gap: var(--s6); }
      .mobile-menu-btn { display: inline-flex; }
      .sidebar-mobile-head { display: flex; }
      .sidebar {
        position: fixed; top: 0; left: 0; bottom: 0; z-index: 35;
        transform: translateX(-100%); transition: transform 0.2s ease;
        box-shadow: 12px 0 32px rgba(0, 0, 0, 0.5); padding-top: var(--s5);
      }
      .sidebar.open { transform: translateX(0); }
      .main-area { padding: var(--s5) var(--s4) var(--s8); }
      .grid-2, .grid-3 { grid-template-columns: 1fr; }
      .home-task-row { flex-direction: column; }
    }
    @media (max-width: 480px) {
      .main-area { padding: var(--s4) var(--s3) var(--s8); }
      .card, .home-task-box, .modal { padding: var(--s4); }
      .topbar { padding: 8px var(--s3); display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; gap: 8px; }
      .topbar-left { display: contents; }
      .topbar-brand-row { display: flex; align-items: center; gap: 8px; min-width: 0; grid-column: 1; grid-row: 1; }
      .topbar-right { grid-column: 2; grid-row: 1; }
      .ws-menu-wrap { grid-column: 1 / -1; grid-row: 2; width: 100%; }
      .ws-menu-wrap .menu-trigger { width: 100%; justify-content: space-between; }
      .brand-name { font-size: 13px; letter-spacing: 0.14em; }
      .menu-popover, .menu-popover.align-right { position: fixed; top: 104px; left: 12px; right: 12px; max-width: none; min-width: 0; }
      .menu-popover.inline-pop { position: absolute; top: auto; bottom: calc(100% + 6px); left: auto; right: 0; min-width: 165px; max-width: 240px; }
      .stepper { gap: 3px; }
      .step-node { font-size: 11px; }
    }
  </style>
</head>
<body>
  <div id="app-root">
    <main class="access-page" aria-live="polite">
      <div class="loading-card">
        <div class="spinner" aria-hidden="true"></div>
        <span>Checking your session…</span>
      </div>
    </main>
  </div>

  <script>
    const TOKEN_KEY = 'kv_token';
    const WS_KEY = 'kv_ws';

    const ROLE_LABELS = { owner: 'Owner', admin: 'Admin', manager: 'Manager', member: 'Member', reviewer: 'Reviewer' };
    const HIDDEN_AGENT_IDS = new Set(['builtin-customer-ops', 'builtin-assistant']);
    const HIDDEN_INTEGRATION_KEYS = new Set(['weather_api', 'chinook_db']);

    const EXAMPLE_TASKS = [
      'Summarize our client onboarding steps into a short checklist',
      'Draft an executive brief outlining key priorities and risks',
      'Write a clear follow-up email summarizing project milestones',
    ];

    const INTEGRATION_COPY = {
      web_search: { name: 'Web search', desc: 'Allows teams to look up current public information online.' },
      knowledge_base: { name: 'Workspace knowledge', desc: 'Allows teams to read and cite documents saved in this workspace.' },
      email_drafts: { name: 'Inbox drafts', desc: 'Allows organizing incoming messages and drafting replies for review.' },
      file_export: { name: 'File export', desc: 'Allows downloading finished task results as Markdown, text, or JSON.' },
      academic_research: { name: 'Research papers', desc: 'Allows searching open-access scientific and industry papers.' },
      live_feeds: { name: 'Public feeds', desc: 'Allows pulling recent news, filings, and public economic figures.' },
    };

    const STATUS_LABELS = {
      completed: { label: 'Completed', cls: 'badge-ok' },
      awaiting_approval: { label: 'Needs approval', cls: 'badge-warn' },
      running: { label: 'Working', cls: 'badge-accent' },
      rejected: { label: 'Rejected', cls: 'badge-err' },
      cancelled: { label: 'Cancelled', cls: 'badge-err' },
      failed: { label: 'Failed', cls: 'badge-err' },
    };

    const DOC_TYPE_LABELS = { markdown: 'Document', text: 'Note', policy: 'Policy', notes: 'Notes', research: 'Research', json: 'Data', live_data: 'Saved feed' };

    const ACTION_LABELS = {
      'workspace.initialized': 'Workspace created',
      'workspace.created': 'Workspace created',
      'policy.updated': 'Model policy updated',
      'member.upserted': 'Member added or updated',
      'member.role_updated': 'Member role changed',
      'member.removed': 'Member removed',
      'agent.created': 'Custom agent created',
      'agent.deleted': 'Custom agent deleted',
      'knowledge.indexed': 'Document added',
      'knowledge.deleted': 'Document removed',
      'integration.connected': 'Integration enabled',
      'integration.revoked': 'Integration revoked',
      'mission.completed': 'Task completed',
      'mission.awaiting_approval': 'Task paused for approval',
      'mission.approve': 'Task approved',
      'mission.edit': 'Task edited and approved',
      'mission.reject': 'Task rejected',
      'mission.cancelled': 'Task cancelled',
      'mission.failed': 'Task failed',
      'mission.exported': 'Task result exported',
      'access.denied': 'Restricted action blocked',
    };

    const NAV_ITEMS = [
      { id: 'home', label: 'Home', icon: '⌂' },
      { id: 'new-task', label: 'New Task', icon: '+' },
      { id: 'teams', label: 'Teams', icon: '◈' },
      { id: 'knowledge', label: 'Knowledge', icon: '▤' },
      { id: 'history', label: 'History', icon: '◷' },
      { id: 'settings', label: 'Settings', icon: '⚙' },
    ];

    const SETTINGS_TABS = [
      { id: 'members', label: 'Members', roles: ['owner', 'admin'] },
      { id: 'integrations', label: 'Integrations', roles: ['owner', 'admin'] },
      { id: 'model-policy', label: 'Model policy', roles: ['owner', 'admin'] },
      { id: 'memory', label: 'Memory', roles: ['owner', 'admin', 'manager', 'member', 'reviewer'] },
      { id: 'audit-log', label: 'Audit log', roles: ['owner', 'admin', 'manager', 'reviewer'] },
    ];

    const VIEW_HELP = {
      home: { title: 'Home', text: 'Enter a task or pick an example to start right away. Any tasks waiting for your approval appear below.', points: ['Use New Task to choose a format, team, or approval requirement.', 'Switch workspaces anytime from the top bar.'] },
      'new-task': { title: 'New Task', text: 'Describe what you need in plain English, pick a format and team, and watch each step finish beside the result.', points: ['Open Advanced options to require approval before finishing.', 'Copy or export finished results anytime.'] },
      teams: { title: 'Teams', text: 'Ready-made teams handle common business work. Click Create agent to save your own instructions.', points: ['Click Use on any team to jump straight into New Task.', 'Custom agents stay private to this workspace.'] },
      knowledge: { title: 'Knowledge', text: 'Add policies, notes, or files so teams answer using your workspace context.', points: ['Search looks inside the text of all documents in this workspace.', 'Removing a document stops teams from using it immediately.'] },
      history: { title: 'History', text: 'Review every task run in this workspace, check status, and open or export saved results.', points: ['Tasks needing approval can be reviewed straight from the detail view.'] },
      settings: { title: 'Settings', text: 'Manage workspace memory and administrative settings available to your role.', points: ['Disabling an integration stops teams from using it right away.', 'Only workspace admins can edit members, integrations, or model policy.'] },
    };

    const state = {
      token: localStorage.getItem(TOKEN_KEY) || '',
      user: null,
      workspaces: [],
      activeWorkspace: null,
      activeView: 'home',
      settingsTab: 'memory',
      authMode: 'login',
      authNotice: null,
      authDraft: { name: '', email: '' },
      submitting: false,
      helpOpen: false,
      sidebarOpen: false,
      openMenu: null,
      exportMenuOpen: false,
      wsModalOpen: false,
      wsError: null,
      wsDraftName: '',
      wsDraftType: 'business',
      agentModalOpen: false,
      agentError: null,
      agentDraft: { name: '', purpose: '', instructions: '', visibility: 'private', kb: true, web: true, appr: false },
      docModalOpen: false,
      docError: null,
      docDraftContent: '',
      docDraftTitle: '',
      docDraftType: 'markdown',
      memberModalOpen: false,
      memberError: null,
      memberDraft: { name: '', email: '', role: 'member' },
      historyModalTask: null,
      confirmModal: null,
      toastText: '',
      lastFocus: null,

      // Data & loading states
      missions: [], missionsLoading: false, missionsError: '',
      agents: { builtin: [], custom: [] }, agentsLoading: false, agentsError: '',
      docs: [], docsLoading: false, docsError: '', docFilter: '', docSearchResults: null, docSearchQuery: '', docSearching: false,
      members: [], membersLoading: false, membersError: '',
      integrations: [], intsLoading: false, intsError: '',
      memory: { email_memories: [], deep_agent_memories: [] }, memLoading: false, memError: '',
      auditLogs: [], auditLoading: false, auditError: '',
      policySaving: false, policyNotice: null,

      // Home & New Task state
      homeTaskInput: '',
      task: {
        objective: '',
        format: 'report',
        agentRef: 'auto',
        requireApproval: false,
        advancedOpen: false,
        id: null,
        status: 'idle', // idle | running | awaiting_approval | completed | rejected | cancelled | failed
        stage: 0, // 0..5 simple stepper
        output: '',
        sources: [],
        error: '',
        approvalReason: '',
        approvalNote: '',
        deciding: false,
      },
    };

    const esc = (v) => String(v ?? '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

    const currentRole = () => (state.activeWorkspace?.my_role || 'member').toLowerCase();
    const canApprove = () => ['owner', 'admin', 'manager', 'reviewer'].includes(currentRole());
    const canManageKnowledge = () => ['owner', 'admin', 'manager'].includes(currentRole());
    const canDeleteAgent = () => ['owner', 'admin'].includes(currentRole());
    const allowedSettingsTabs = () => SETTINGS_TABS.filter((t) => t.roles.includes(currentRole()));
    const visibleBuiltinAgents = () => (state.agents.builtin || []).filter((a) => !HIDDEN_AGENT_IDS.has(a.id));

    function fmtDate(iso) {
      if (!iso) return '';
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return String(iso).slice(0, 10);
      return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
    }
    function fmtDateTime(iso) {
      if (!iso) return '';
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return String(iso).replace('T', ' ').slice(0, 16);
      return d.toLocaleString(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
    }
    function statusBadge(st) {
      const m = STATUS_LABELS[st] || { label: st || 'Ready', cls: '' };
      return `<span class="badge ${m.cls}">${esc(m.label)}</span>`;
    }

    function renderMarkdown(raw) {
      const text = String(raw || '').trim();
      if (!text) return '';
      const blocks = [];
      const work = text.replace(/```([\s\S]*?)```/g, (_, code) => {
        const idx = blocks.length;
        blocks.push(`<pre><code>${esc(code.replace(/^\w+\n/, ''))}</code></pre>`);
        return `\u0000B${idx}\u0000`;
      });
      const inline = (s) => esc(s)
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(/\*([^*]+)\*/g, '<em>$1</em>')
        .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
      const lines = work.split('\n');
      let out = '', list = null;
      const close = () => { if (list) { out += `</${list}>`; list = null; } };
      for (const rawLine of lines) {
        const ln = rawLine.trim();
        if (!ln) { close(); continue; }
        const bm = ln.match(/^\u0000B(\d+)\u0000$/);
        if (bm) { close(); out += blocks[Number(bm[1])]; continue; }
        if (/^(?:-{3,}|\*{3,}|_{3,})$/.test(ln)) { close(); out += '<hr class="md-hr" />'; continue; }
        if (ln.startsWith('### ')) { close(); out += `<h3>${inline(ln.slice(4))}</h3>`; continue; }
        if (ln.startsWith('## ')) { close(); out += `<h2>${inline(ln.slice(3))}</h2>`; continue; }
        if (ln.startsWith('# ')) { close(); out += `<h1>${inline(ln.slice(2))}</h1>`; continue; }
        if (/^[-*]\s+/.test(ln)) { if (list !== 'ul') { close(); out += '<ul>'; list = 'ul'; } out += `<li>${inline(ln.replace(/^[-*]\s+/, ''))}</li>`; continue; }
        if (/^\d+\.\s+/.test(ln)) { if (list !== 'ol') { close(); out += '<ol>'; list = 'ol'; } out += `<li>${inline(ln.replace(/^\d+\.\s+/, ''))}</li>`; continue; }
        close(); out += `<p>${inline(ln)}</p>`;
      }
      close();
      return out;
    }

    function showToast(msg, isError = false) {
      state.toastText = msg;
      let el = document.getElementById('kv-toast');
      if (!el) {
        el = document.createElement('div');
        el.id = 'kv-toast';
        el.setAttribute('role', 'status');
        document.body.appendChild(el);
      }
      el.className = 'toast';
      el.style.borderColor = isError ? 'var(--err-border)' : 'var(--border-strong)';
      el.style.color = isError ? 'var(--err)' : 'var(--text)';
      el.textContent = msg;
      clearTimeout(showToast._t);
      showToast._t = setTimeout(() => { state.toastText = ''; el.remove(); }, 3200);
    }

    function clearSession(notice = null) {
      state.token = ''; state.user = null; state.workspaces = []; state.activeWorkspace = null;
      state.helpOpen = false; state.sidebarOpen = false; state.openMenu = null; state.exportMenuOpen = false;
      state.wsModalOpen = false; state.agentModalOpen = false; state.docModalOpen = false;
      state.memberModalOpen = false; state.historyModalTask = null; state.confirmModal = null;
      state.authDraft = { name: '', email: '' }; state.authNotice = notice;
      state.missions = []; state.agents = { builtin: [], custom: [] }; state.docs = [];
      state.members = []; state.integrations = []; state.auditLogs = [];
      state.memory = { email_memories: [], deep_agent_memories: [] };
      localStorage.removeItem(TOKEN_KEY); localStorage.removeItem(WS_KEY);
      if (window.location.hash) history.replaceState(null, '', window.location.pathname + window.location.search);
    }

    function humanizeApprovalReason(raw) {
      const s = String(raw || '').trim();
      if (!s) return 'Please review the draft below before finalizing.';
      if (/explicitly configured to require human review/i.test(s)) {
        return 'Approval is required before finishing this task.';
      }
      return s.replace(/\bMission\b/g, 'Task').replace(/\bmission\b/g, 'task');
    }
    function normalizeFormat(fmt) {
      const s = String(fmt || '').trim().toLowerCase();
      if (s === 'email' || s === 'email draft' || s === 'email_draft') return 'email draft';
      if (s === 'action plan' || s === 'action_plan') return 'action plan';
      if (['report', 'brief', 'checklist'].includes(s)) return s;
      return 'report';
    }
    function syncActiveInputs() {
      const hi = document.getElementById('home-task-input');
      if (hi) state.homeTaskInput = hi.value;
      const to = document.getElementById('task-objective');
      if (to) state.task.objective = to.value;
      const tf = document.getElementById('task-format');
      if (tf) state.task.format = normalizeFormat(tf.value);
      const tt = document.getElementById('task-team');
      if (tt) state.task.agentRef = tt.value;
      const an = document.getElementById('approval-note');
      if (an) state.task.approvalNote = an.value;
    }

    function redirectExpiredSession(showNotice = true) {
      const hadUser = !!state.user;
      clearSession(showNotice && hadUser ? { type: 'warn', text: 'Your session expired. Please sign in again.' } : null);
      state.authMode = 'login';
      renderAccess();
    }

    async function api(url, opts = {}, { skipAuthRedirect = false } = {}) {
      const headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) };
      if (state.token) headers['Authorization'] = `Bearer ${state.token}`;
      if (state.activeWorkspace?.id) headers['X-Workspace-Id'] = state.activeWorkspace.id;
      const resp = await fetch(url, { ...opts, headers });
      const data = await resp.json().catch(() => ({}));
      if (resp.status === 401 && !skipAuthRedirect) {
        redirectExpiredSession();
        const err = new Error('Your session expired. Please sign in again.');
        err.handled = true; throw err;
      }
      if (!resp.ok) throw new Error(data.error || 'Something went wrong. Please try again.');
      return data;
    }

    async function exportMissionFile(missionId, fmt) {
      state.exportMenuOpen = false;
      try {
        const headers = {};
        if (state.token) headers['Authorization'] = `Bearer ${state.token}`;
        if (state.activeWorkspace?.id) headers['X-Workspace-Id'] = state.activeWorkspace.id;
        const resp = await fetch(`/api/missions/${encodeURIComponent(missionId)}/export?format=${encodeURIComponent(fmt)}`, { headers });
        if (resp.status === 401) { redirectExpiredSession(); return; }
        if (!resp.ok) { const d = await resp.json().catch(() => ({})); throw new Error(d.error || 'Could not export this file.'); }
        const blob = await resp.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a'); a.href = url; a.download = `krichvora-task-${missionId}.${fmt}`;
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        showToast(`Exported as .${fmt}`);
      } catch (err) { showToast(err.message, true); }
    }

    /* ---------------- Data Loaders ---------------- */
    async function loadMissions() {
      state.missionsLoading = true; state.missionsError = '';
      if (['home', 'history'].includes(state.activeView)) renderShell();
      try {
        const r = await api('/api/missions');
        state.missions = r.missions || [];
      } catch (e) { if (!e.handled) state.missionsError = e.message; }
      state.missionsLoading = false;
      if (['home', 'history'].includes(state.activeView)) renderShell();
    }
    async function loadAgents() {
      state.agentsLoading = true; state.agentsError = '';
      if (['teams', 'new-task'].includes(state.activeView)) renderShell();
      try {
        const r = await api('/api/agents');
        state.agents = { builtin: r.builtin || [], custom: r.custom || [] };
      } catch (e) { if (!e.handled) state.agentsError = e.message; }
      state.agentsLoading = false;
      if (['teams', 'new-task'].includes(state.activeView)) renderShell();
    }
    async function loadDocs() {
      state.docsLoading = true; state.docsError = '';
      if (state.activeView === 'knowledge') renderShell();
      try {
        const r = await api('/api/knowledge');
        state.docs = r.docs || [];
      } catch (e) { if (!e.handled) state.docsError = e.message; }
      state.docsLoading = false;
      if (state.activeView === 'knowledge') renderShell();
    }
    async function loadSettingsData(tab = state.settingsTab) {
      if (tab === 'members') {
        state.membersLoading = true; state.membersError = ''; renderShell();
        try { const r = await api('/api/members'); state.members = r.members || []; }
        catch (e) { if (!e.handled) state.membersError = e.message; }
        state.membersLoading = false; renderShell();
      } else if (tab === 'integrations') {
        state.intsLoading = true; state.intsError = ''; renderShell();
        try { const r = await api('/api/integrations'); state.integrations = r.integrations || []; }
        catch (e) { if (!e.handled) state.intsError = e.message; }
        state.intsLoading = false; renderShell();
      } else if (tab === 'memory') {
        state.memLoading = true; state.memError = ''; renderShell();
        try { const r = await api('/api/memory'); state.memory = r || { email_memories: [], deep_agent_memories: [] }; }
        catch (e) { if (!e.handled) state.memError = e.message; }
        state.memLoading = false; renderShell();
      } else if (tab === 'audit-log') {
        state.auditLoading = true; state.auditError = ''; renderShell();
        try { const r = await api('/api/audit'); state.auditLogs = r.logs || []; }
        catch (e) { if (!e.handled) state.auditError = e.message; }
        state.auditLoading = false; renderShell();
      }
    }

    function loadViewData(view) {
      if (view === 'home') loadMissions();
      if (view === 'new-task') loadAgents();
      if (view === 'teams') loadAgents();
      if (view === 'knowledge') loadDocs();
      if (view === 'history') loadMissions();
      if (view === 'settings') loadSettingsData(state.settingsTab);
    }

    /* ---------------- Routing ---------------- */
    function parseHashView() {
      const raw = (window.location.hash || '').replace(/^#\/?/, '').trim();
      return NAV_ITEMS.some((i) => i.id === raw) ? raw : 'home';
    }
    function navigate(viewId) {
      const next = NAV_ITEMS.some((i) => i.id === viewId) ? viewId : 'home';
      state.activeView = next;
      state.helpOpen = false;
      state.sidebarOpen = false;
      state.openMenu = null;
      state.exportMenuOpen = false;
      if (next === 'settings') {
        const tabs = allowedSettingsTabs();
        if (!tabs.some((t) => t.id === state.settingsTab)) state.settingsTab = tabs[0]?.id || 'memory';
      }
      if (window.location.hash !== `#${next}`) window.location.hash = `#${next}`;
      renderShell();
      loadViewData(next);
    }
    function setSettingsTab(tabId) {
      if (!allowedSettingsTabs().some((t) => t.id === tabId)) return;
      state.settingsTab = tabId; state.policyNotice = null; state.openMenu = null;
      renderShell(); loadSettingsData(tabId);
    }
    window.addEventListener('hashchange', () => {
      if (!state.user) return;
      const next = parseHashView();
      if (next !== state.activeView) {
        state.activeView = next; state.helpOpen = false; state.sidebarOpen = false; state.openMenu = null;
        renderShell(); loadViewData(next);
      }
    });

    /* ---------------- Access View ---------------- */
    function renderAccess() {
      const isLogin = state.authMode === 'login';
      const notice = state.authNotice ? `<div class="alert alert-${esc(state.authNotice.type)}" role="alert">${esc(state.authNotice.text)}</div>` : '';
      document.getElementById('app-root').innerHTML = `
        <main class="access-page">
          <div class="access-layout">
            <section class="landing-copy" aria-label="About KRICHVORA">
              <div class="brand">
                <img src="/brand/krichvora-mark-dark.svg" alt="" width="30" height="30" />
                <span class="brand-name">KRICHVORA</span>
              </div>
              <h1>Get real work done with AI teams you control.</h1>
              <p>Describe a task in plain English, watch specialized agents work through it, approve important steps, and download the finished result.</p>
              <ul class="landing-points">
                <li><span class="point-dot" aria-hidden="true"></span>Private workspace for your documents and history</li>
                <li><span class="point-dot" aria-hidden="true"></span>Human review before important actions go out</li>
                <li><span class="point-dot" aria-hidden="true"></span>Clear step-by-step progress and final results</li>
              </ul>
            </section>
            <section class="card" aria-label="${isLogin ? 'Sign in' : 'Create account'}">
              <div class="seg-tabs" role="tablist" aria-label="Account access">
                <button type="button" class="seg-tab" role="tab" aria-selected="${isLogin}" onclick="setAuthMode('login')">Sign in</button>
                <button type="button" class="seg-tab" role="tab" aria-selected="${!isLogin}" onclick="setAuthMode('register')">Register</button>
              </div>
              <h2 class="card-title">${isLogin ? 'Welcome back' : 'Create your account'}</h2>
              <p class="card-sub">${isLogin ? 'Sign in to access your workspace.' : 'Get a private workspace ready in seconds.'}</p>
              ${notice}
              <form id="auth-form" role="tabpanel" aria-label="${isLogin ? 'Sign in form' : 'Register form'}" onsubmit="handleAuthSubmit(event)" novalidate>
                ${!isLogin ? `<div class="field"><label for="auth-name">Full name</label><input id="auth-name" type="text" autocomplete="name" placeholder="Enter your name" value="${esc(state.authDraft.name)}" required /></div>` : ''}
                <div class="field"><label for="auth-email">Email address</label><input id="auth-email" type="email" autocomplete="email" placeholder="you@company.com" value="${esc(state.authDraft.email)}" required /></div>
                <div class="field"><label for="auth-password">Password</label><input id="auth-password" type="password" autocomplete="${isLogin ? 'current-password' : 'new-password'}" placeholder="${isLogin ? 'Enter your password' : 'Create a password'}" minlength="6" required />${!isLogin ? '<span class="field-hint">Use at least 6 characters.</span>' : ''}</div>
                <button type="submit" class="btn btn-primary btn-block" id="auth-submit-btn" ${state.submitting ? 'disabled' : ''}>${state.submitting ? (isLogin ? 'Signing in…' : 'Creating account…') : (isLogin ? 'Sign in' : 'Create account')}</button>
              </form>
            </section>
          </div>
          <footer class="site-footer access-footer" aria-label="Public information">
            <span>KRICHVORA</span>
            <a href="/about">About &amp; FAQ</a>
            <a href="/privacy">Privacy Policy</a>
            <a href="/terms">Terms</a>
            <a href="/contact">Contact</a>
          </footer>
        </main>
      `;
    }

    function setAuthMode(mode) {
      if (state.authMode === mode) return;
      state.authDraft.email = document.getElementById('auth-email')?.value || state.authDraft.email;
      state.authDraft.name = document.getElementById('auth-name')?.value || state.authDraft.name;
      state.authMode = mode; state.authNotice = null; renderAccess();
      document.getElementById(mode === 'register' ? 'auth-name' : 'auth-email')?.focus();
    }

    async function handleAuthSubmit(ev) {
      ev.preventDefault(); if (state.submitting) return;
      const isLogin = state.authMode === 'login';
      const email = (document.getElementById('auth-email')?.value || '').trim();
      const password = document.getElementById('auth-password')?.value || '';
      const name = (document.getElementById('auth-name')?.value || '').trim();
      state.authDraft = { name, email };
      if (!email || !email.includes('@')) { state.authNotice = { type: 'error', text: 'Please enter a valid email address.' }; renderAccess(); document.getElementById('auth-email')?.focus(); return; }
      if (!isLogin && !name) { state.authNotice = { type: 'error', text: 'Please enter your name.' }; renderAccess(); document.getElementById('auth-name')?.focus(); return; }
      if (password.length < (isLogin ? 1 : 6)) { state.authNotice = { type: 'error', text: isLogin ? 'Please enter your password.' : 'Password must be at least 6 characters.' }; renderAccess(); document.getElementById('auth-password')?.focus(); return; }
      state.submitting = true; state.authNotice = null;
      const btn = document.getElementById('auth-submit-btn');
      if (btn) { btn.disabled = true; btn.textContent = isLogin ? 'Signing in…' : 'Creating account…'; }
      try {
        const res = await api(isLogin ? '/api/auth/login' : '/api/auth/register', { method: 'POST', body: JSON.stringify(isLogin ? { email, password } : { name, email, password }) }, { skipAuthRedirect: true });
        state.token = res.token; state.user = res.user;
        localStorage.setItem(TOKEN_KEY, res.token);
        if (res.active_workspace_id) localStorage.setItem(WS_KEY, res.active_workspace_id);
        await loadWorkspacesAndRender();
      } catch (err) {
        state.submitting = false; state.authNotice = { type: 'error', text: err.message || 'Unable to sign in.' };
        renderAccess(); document.getElementById('auth-password')?.focus();
      } finally { state.submitting = false; }
    }

    async function loadWorkspacesAndRender() {
      const savedWs = localStorage.getItem(WS_KEY) || '';
      const wsRes = await api('/api/workspaces');
      if (!wsRes.authenticated || !wsRes.user) { redirectExpiredSession(); return; }
      state.user = wsRes.user; state.workspaces = wsRes.workspaces || [];
      state.activeWorkspace = state.workspaces.find((w) => w.id === savedWs) || state.workspaces[0] || null;
      if (state.activeWorkspace) localStorage.setItem(WS_KEY, state.activeWorkspace.id);
      state.activeView = parseHashView();
      if (!window.location.hash) history.replaceState(null, '', '#home');
      const tabs = allowedSettingsTabs();
      if (!tabs.some((t) => t.id === state.settingsTab)) state.settingsTab = tabs[0]?.id || 'memory';
      renderShell();
      loadViewData(state.activeView);
    }

    /* ---------------- View Renderers ---------------- */
    function renderHome() {
      const pending = state.missions.filter((m) => m.status === 'awaiting_approval');
      const recent = state.missions.slice(0, 5);
      const pendingHtml = state.missionsLoading
        ? `<div class="loading-card"><div class="spinner"></div><span>Loading approvals…</span></div>`
        : state.missionsError
          ? `<div class="empty-state"><h3>Unable to load approvals</h3><p>Check the error below and try again.</p></div>`
          : pending.length
          ? `<div class="list">${pending.map((m) => `
              <div class="list-row">
                <div class="list-row-main">
                  <div class="list-row-title">${esc(m.title)}</div>
                  <div class="list-row-meta">${esc(m.agent_name)} · ${fmtDateTime(m.created_at)}</div>
                </div>
                <div class="list-row-actions">
                  ${statusBadge(m.status)}
                  <button type="button" class="btn btn-secondary btn-sm" onclick="openTaskInRunner('${esc(m.id)}')">Review</button>
                </div>
              </div>`).join('')}</div>`
          : `<div class="empty-state"><h3>No pending approvals</h3><p>When a task needs your review before finishing, it shows up here.</p></div>`;

      const recentHtml = state.missionsLoading
        ? `<div class="loading-card"><div class="spinner"></div><span>Loading recent tasks…</span></div>`
        : state.missionsError
          ? `<div class="alert alert-error" role="alert">${esc(state.missionsError)} <button type="button" class="btn btn-secondary btn-sm" style="margin-left:8px;" onclick="loadMissions()">Retry</button></div>`
          : recent.length
            ? `<div class="list">${recent.map((m) => `
                <div class="list-row">
                  <div class="list-row-main">
                    <div class="list-row-title">${esc(m.title)}</div>
                    <div class="list-row-meta">${esc(fmtDate(m.created_at))} · ${esc(m.deliverable_type)}</div>
                  </div>
                  <div class="list-row-actions">
                    ${statusBadge(m.status)}
                    <button type="button" class="btn btn-ghost btn-sm" onclick="openHistoryDetail('${esc(m.id)}')">View</button>
                  </div>
                </div>`).join('')}</div>`
            : `<div class="empty-state"><h3>No tasks yet</h3><p>Describe your first task above or choose one of the examples to get started.</p></div>`;

      return `
        <div class="page-head">
          <div>
            <h1>Home</h1>
            <p>Describe what you need done. Watch agents work, approve key steps, and get the result.</p>
          </div>
        </div>

        <form class="home-task-box" onsubmit="startFromHome(event)">
          <label for="home-task-input" style="display:block;font-size:13px;font-weight:500;color:var(--text-2);margin-bottom:8px;">What would you like done?</label>
          <div class="home-task-row">
            <input id="home-task-input" type="text" placeholder="Describe a task in plain English…" value="${esc(state.homeTaskInput)}" oninput="state.homeTaskInput=this.value" onchange="state.homeTaskInput=this.value" />
            <button type="submit" class="btn btn-primary">Start task</button>
          </div>
          <div class="chips" aria-label="Example tasks">
            ${EXAMPLE_TASKS.map((ex, i) => `<button type="button" class="chip" onclick="useExampleTask(${i})">${esc(ex)}</button>`).join('')}
          </div>
        </form>

        <section class="section-gap" aria-label="Pending approvals">
          <h2 class="section-title">Pending approvals</h2>
          ${pendingHtml}
        </section>

        <section class="section-gap" aria-label="Recent tasks">
          <div class="row-between" style="margin-bottom:var(--s3);">
            <h2 class="section-title" style="margin:0;">Recent tasks</h2>
            ${state.missions.length ? `<button type="button" class="btn btn-ghost btn-sm" onclick="navigate('history')">View all</button>` : ''}
          </div>
          ${recentHtml}
        </section>
      `;
    }

    function renderStepper() {
      const steps = ['Plan', 'Work', 'Check', 'Approve', 'Done'];
      const st = state.task.status;
      const stage = state.task.stage;
      return `
        <div class="stepper" role="list" aria-label="Task progress">
          ${steps.map((lbl, idx) => {
            const num = idx + 1;
            let cls = '';
            if (st === 'completed') cls = 'done';
            else if (st === 'failed' || st === 'rejected' || st === 'cancelled') cls = num < stage ? 'done' : (num === stage ? 'err' : '');
            else if (st === 'awaiting_approval') cls = num < 4 ? 'done' : (num === 4 ? 'warn' : '');
            else if (st === 'running') cls = num < stage ? 'done' : (num === stage ? 'active' : '');
            return `<div class="step-node ${cls}" role="listitem"><span class="step-circle">${cls === 'done' ? '✓' : num}</span><span>${lbl}</span></div>`;
          }).join('')}
        </div>
      `;
    }

    function renderNewTask() {
      const t = state.task;
      const teamOptions = [
        `<option value="auto" ${t.agentRef === 'auto' ? 'selected' : ''}>Best match automatically</option>`,
        ...(state.agents.custom || []).map((a) => `<option value="${esc(a.id)}" ${t.agentRef === a.id ? 'selected' : ''}>${esc(a.name)} (custom)</option>`),
        ...visibleBuiltinAgents().map((a) => `<option value="${esc(a.id)}" ${t.agentRef === a.id ? 'selected' : ''}>${esc(a.name)}</option>`),
      ].join('');

      const canAct = t.status === 'completed' || t.status === 'awaiting_approval' || !!t.output;
      const busy = t.status === 'running';

      return `
        <div class="page-head">
          <div>
            <h1>New Task</h1>
            <p>Describe your objective, pick a format and team, and review the result side by side.</p>
          </div>
          ${t.id && (t.status === 'running' || t.status === 'awaiting_approval') ? `<button type="button" class="btn btn-danger btn-sm" onclick="cancelActiveTask()">Cancel task</button>` : ''}
        </div>

        <div class="task-layout">
          <form class="card" onsubmit="runTask(event)" novalidate>
            <div class="field">
              <label for="task-objective">Task objective</label>
              <textarea id="task-objective" placeholder="Describe what you want created, researched, or reviewed…" oninput="state.task.objective=this.value" onchange="state.task.objective=this.value" ${busy ? 'disabled' : ''}>${esc(t.objective)}</textarea>
            </div>
            <div class="grid-2">
              <div class="field">
                <label for="task-format">Output format</label>
                <select id="task-format" onchange="state.task.format=this.value" ${busy ? 'disabled' : ''}>
                  <option value="report" ${t.format === 'report' ? 'selected' : ''}>Report</option>
                  <option value="brief" ${t.format === 'brief' ? 'selected' : ''}>Brief</option>
                  <option value="email draft" ${t.format === 'email draft' ? 'selected' : ''}>Email draft</option>
                  <option value="action plan" ${t.format === 'action plan' ? 'selected' : ''}>Action plan</option>
                  <option value="checklist" ${t.format === 'checklist' ? 'selected' : ''}>Checklist</option>
                </select>
              </div>
              <div class="field">
                <label for="task-team">Team</label>
                <select id="task-team" onchange="state.task.agentRef=this.value" ${busy ? 'disabled' : ''}>${teamOptions}</select>
              </div>
            </div>
            <details class="advanced" ${t.advancedOpen ? 'open' : ''} ontoggle="state.task.advancedOpen=this.open">
              <summary>Advanced options</summary>
              <label class="check-label">
                <input type="checkbox" ${t.requireApproval ? 'checked' : ''} onchange="state.task.requireApproval=this.checked" ${busy ? 'disabled' : ''} />
                <span>Pause for my approval before completing the task</span>
              </label>
            </details>
            ${t.error ? `<div class="alert alert-error" role="alert">${esc(t.error)}</div>` : ''}
            <div class="row">
              <button type="submit" class="btn btn-primary" ${busy ? 'disabled' : ''}>${busy ? 'Working…' : 'Run task'}</button>
              ${t.id || t.output ? `<button type="button" class="btn btn-secondary" onclick="resetTask()" ${busy ? 'disabled' : ''}>Start fresh</button>` : ''}
            </div>
          </form>

          <section class="card" aria-label="Progress and result">
            <div class="row-between" style="margin-bottom:var(--s3);">
              <h2 class="card-title" style="margin:0;font-size:16px;">Progress &amp; result</h2>
              ${t.status !== 'idle' ? statusBadge(t.status) : '<span class="badge">Ready</span>'}
            </div>
            ${renderStepper()}

            ${t.status === 'awaiting_approval' ? `
              <div class="approval-card" role="region" aria-label="Approval needed">
                <h3>Approval needed</h3>
                <p>${esc(humanizeApprovalReason(t.approvalReason))}</p>
                ${canApprove() ? `
                  <div class="field" style="margin-bottom:var(--s3);">
                    <label for="approval-note">Note or edited text (optional)</label>
                    <textarea id="approval-note" style="min-height:76px;" placeholder="Add a note, rejection reason, or replacement draft…" oninput="state.task.approvalNote=this.value" onchange="state.task.approvalNote=this.value">${esc(t.approvalNote)}</textarea>
                  </div>
                  <div class="row">
                    <button type="button" class="btn btn-secondary btn-sm" onclick="decideActiveTask('approve')" ${t.deciding ? 'disabled' : ''}>${t.deciding ? 'Saving…' : 'Approve'}</button>
                    <button type="button" class="btn btn-secondary btn-sm" onclick="decideActiveTask('edit')" ${t.deciding ? 'disabled' : ''}>Edit &amp; approve</button>
                    <button type="button" class="btn btn-danger btn-sm" onclick="decideActiveTask('reject')" ${t.deciding ? 'disabled' : ''}>Reject</button>
                  </div>
                ` : `<p style="margin:0;font-size:13px;color:var(--text-2);">Waiting for a workspace reviewer or admin to approve this task.</p>`}
              </div>
            ` : ''}

            <div class="result-box" id="task-result-box" aria-live="polite">
              ${t.output
                ? renderMarkdown(t.output)
                : (t.status === 'running'
                    ? `<div class="loading-card" style="padding:var(--s6) 0;"><div class="spinner"></div><span>Your team is working on this task…</span></div>`
                    : `<p style="color:var(--text-muted);text-align:center;padding:var(--s6) 0;">Your finished result will appear here.</p>`)}
            </div>

            ${canAct && t.output ? `
              <div class="row-between" style="margin-top:var(--s4);">
                <span style="font-size:12px;color:var(--text-muted);">${t.sources.length ? `${t.sources.length} source${t.sources.length === 1 ? '' : 's'} used` : 'No external sources attached'}</span>
                <div class="row">
                  <button type="button" class="btn btn-secondary btn-sm" onclick="copyText(state.task.output)">Copy</button>
                  ${t.id ? `
                    <div class="menu-wrap">
                      <button type="button" class="btn btn-secondary btn-sm" aria-haspopup="menu" aria-expanded="${state.exportMenuOpen}" onclick="state.exportMenuOpen=!state.exportMenuOpen;renderShell()">Export ▾</button>
                      ${state.exportMenuOpen ? `
                        <div class="menu-popover align-right inline-pop pop-up" style="min-width:160px;" role="menu">
                          <button type="button" class="menu-item" onclick="exportMissionFile('${esc(t.id)}','md')">Markdown (.md)</button>
                          <button type="button" class="menu-item" onclick="exportMissionFile('${esc(t.id)}','txt')">Plain text (.txt)</button>
                          <button type="button" class="menu-item" onclick="exportMissionFile('${esc(t.id)}','json')">JSON (.json)</button>
                        </div>
                      ` : ''}
                    </div>
                  ` : ''}
                </div>
              </div>
            ` : ''}
          </section>
        </div>
      `;
    }

    function renderTeams() {
      const builtin = visibleBuiltinAgents();
      const custom = state.agents.custom || [];
      const cards = [
        ...builtin.map((a) => `
          <article class="team-card">
            <div class="row-between"><h2>${esc(a.name)}</h2><span class="badge">Ready</span></div>
            <p>${esc(a.purpose)}</p>
            <div class="row"><button type="button" class="btn btn-secondary btn-sm" onclick="useTeam('${esc(a.id)}')">Use</button></div>
          </article>`),
        ...custom.map((a) => `
          <article class="team-card">
            <div class="row-between"><h2>${esc(a.name)}</h2><span class="badge badge-accent">Custom</span></div>
            <p>${esc(a.purpose)}</p>
            <div class="row">
              <button type="button" class="btn btn-secondary btn-sm" onclick="useTeam('${esc(a.id)}')">Use</button>
              ${canDeleteAgent() ? `<button type="button" class="btn btn-danger btn-sm" onclick="confirmDeleteAgent('${esc(a.id)}')">Delete</button>` : ''}
            </div>
          </article>`),
      ];
      return `
        <div class="page-head">
          <div>
            <h1>Teams</h1>
            <p>Choose a ready-made team or create a custom agent for this workspace.</p>
          </div>
          <button type="button" class="btn btn-primary" onclick="openAgentModal()">Create agent</button>
        </div>
        ${state.agentsLoading
          ? `<div class="loading-card"><div class="spinner"></div><span>Loading teams…</span></div>`
          : state.agentsError
            ? `<div class="alert alert-error" role="alert">${esc(state.agentsError)} <button type="button" class="btn btn-secondary btn-sm" style="margin-left:8px;" onclick="loadAgents()">Retry</button></div>`
            : cards.length
              ? `<div class="grid-2">${cards.join('')}</div>`
              : `<div class="empty-state"><h2>No teams available</h2><p>Create your first custom agent to get started.</p></div>`}
      `;
    }

    function renderKnowledge() {
      const filter = state.docFilter.trim().toLowerCase();
      const filteredDocs = filter
        ? state.docs.filter((d) => `${d.title} ${d.source_type}`.toLowerCase().includes(filter))
        : state.docs;

      return `
        <div class="page-head">
          <div>
            <h1>Knowledge</h1>
            <p>Keep policies, notes, and reference documents available to teams in this workspace.</p>
          </div>
          ${canManageKnowledge() ? `<button type="button" class="btn btn-primary" onclick="openDocModal()">Add document</button>` : ''}
        </div>

        <form class="search-bar" onsubmit="runKnowledgeSearch(event)">
          <label for="kb-search-input" class="sr-only" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);">Search documents</label>
          <input id="kb-search-input" type="search" placeholder="Filter or search documents…" value="${esc(state.docFilter)}" oninput="onDocFilterInput(this.value)" onchange="onDocFilterInput(this.value)" />
          <button type="submit" class="btn btn-secondary" ${state.docSearching ? 'disabled' : ''}>${state.docSearching ? 'Searching…' : 'Search text'}</button>
          ${state.docSearchResults !== null ? `<button type="button" class="btn btn-ghost" onclick="clearKnowledgeSearch()">Clear</button>` : ''}
        </form>

        ${state.docSearchResults !== null ? `
          <section style="margin-bottom:var(--s5);" aria-label="Search results">
            <h2 class="section-title">Matches for “${esc(state.docSearchQuery)}”</h2>
            ${state.docSearchResults.length
              ? `<div class="list">${state.docSearchResults.map((r) => `
                  <div class="list-row"><div class="list-row-main">
                    <div class="list-row-title">${esc(r.title || r.citation || 'Match')}</div>
                    <div class="list-row-meta">${esc((r.text || '').slice(0, 220))}${(r.text || '').length > 220 ? '…' : ''}</div>
                  </div></div>`).join('')}</div>`
              : `<div class="empty-state"><h3>No matching text found</h3><p>Try a different keyword or add a new document.</p></div>`}
          </section>
        ` : ''}

        <section aria-label="Workspace documents">
          <div id="kb-doc-list-wrap">
            ${state.docsLoading
              ? `<div class="loading-card"><div class="spinner"></div><span>Loading documents…</span></div>`
              : state.docsError
                ? `<div class="alert alert-error" role="alert">${esc(state.docsError)} <button type="button" class="btn btn-secondary btn-sm" style="margin-left:8px;" onclick="loadDocs()">Retry</button></div>`
                : filteredDocs.length
                  ? `<div class="list">${filteredDocs.map((d) => `
                      <div class="list-row">
                        <div class="list-row-main">
                          <div class="list-row-title">${esc(d.title)}</div>
                          <div class="list-row-meta">${esc(DOC_TYPE_LABELS[d.source_type] || 'Document')} · Added ${esc(fmtDate(d.indexed_at))}</div>
                        </div>
                        <div class="list-row-actions">
                          ${canManageKnowledge() ? `<button type="button" class="btn btn-danger btn-sm" onclick="confirmDeleteDoc('${esc(d.id)}')">Remove</button>` : ''}
                        </div>
                      </div>`).join('')}</div>`
                  : `<div class="empty-state"><h2>${filter ? 'No documents match your filter' : 'No documents yet'}</h2><p>${filter ? 'Clear your search to see all documents.' : 'Add policies, guides, or notes so teams can use them.'}</p></div>`}
          </div>
        </section>
      `;
    }

    function renderHistory() {
      return `
        <div class="page-head">
          <div>
            <h1>History</h1>
            <p>Review past tasks, check their status, and reopen or export saved results.</p>
          </div>
          <button type="button" class="btn btn-primary" onclick="navigate('new-task')">New task</button>
        </div>
        ${state.missionsLoading
          ? `<div class="loading-card"><div class="spinner"></div><span>Loading history…</span></div>`
          : state.missionsError
            ? `<div class="alert alert-error" role="alert">${esc(state.missionsError)} <button type="button" class="btn btn-secondary btn-sm" style="margin-left:8px;" onclick="loadMissions()">Retry</button></div>`
            : state.missions.length
              ? `<div class="table-wrap"><table>
                  <thead><tr><th>Task</th><th>Status</th><th>Date</th><th>Action</th></tr></thead>
                  <tbody>${state.missions.map((m) => `
                    <tr>
                      <td class="title-cell">${esc(m.title)}</td>
                      <td>${statusBadge(m.status)}</td>
                      <td style="color:var(--text-muted);white-space:nowrap;">${esc(fmtDate(m.created_at))}</td>
                      <td><button type="button" class="btn btn-secondary btn-sm" onclick="openHistoryDetail('${esc(m.id)}')">View</button></td>
                    </tr>`).join('')}</tbody>
                </table></div>`
              : `<div class="empty-state"><h2>No past tasks yet</h2><p>Once you run a task, its result and status are saved here.</p></div>`}
      `;
    }

    function renderSettingsBody(tabId) {
      if (tabId === 'members') {
        if (state.membersLoading) return `<div class="loading-card"><div class="spinner"></div><span>Loading members…</span></div>`;
        if (state.membersError) return `<div class="alert alert-error" role="alert">${esc(state.membersError)} <button type="button" class="btn btn-secondary btn-sm" style="margin-left:8px;" onclick="loadSettingsData('members')">Retry</button></div>`;
        return `
          <div class="row-between" style="margin-bottom:var(--s4);">
            <p style="margin:0;color:var(--text-muted);font-size:13.5px;">People with access to this workspace.</p>
            <button type="button" class="btn btn-primary btn-sm" onclick="openMemberModal()">Add member</button>
          </div>
          ${state.members.length
            ? `<div class="list">${state.members.map((m) => {
                const isSelf = (state.user?.email && m.email && m.email.toLowerCase() === state.user.email.toLowerCase()) || (state.user?.id && m.id === state.user.id);
                const lockSelfOwner = isSelf && m.role === 'owner';
                return `
                <div class="list-row">
                  <div class="list-row-main">
                    <div class="list-row-title">${esc(m.name)} ${isSelf ? '<span class="badge" style="margin-left:6px;font-size:11px;">You</span>' : ''}</div>
                    <div class="list-row-meta">${esc(m.email)}</div>
                  </div>
                  <div class="list-row-actions">
                    <label for="role-${esc(m.id)}" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);">Role for ${esc(m.name)}</label>
                    <select id="role-${esc(m.id)}" ${lockSelfOwner ? 'disabled title="Workspace owner role cannot be changed here"' : ''} style="background:var(--input-bg);color:var(--text);border:1px solid var(--border-strong);border-radius:7px;padding:6px 10px;font-family:inherit;font-size:13px;" onchange="changeMemberRole('${esc(m.id)}',this.value)">
                      ${['member', 'reviewer', 'manager', 'admin', 'owner'].map((r) => `<option value="${r}" ${m.role === r ? 'selected' : ''}>${ROLE_LABELS[r]}</option>`).join('')}
                    </select>
                    ${isSelf ? '' : `<button type="button" class="btn btn-danger btn-sm" onclick="confirmRemoveMember('${esc(m.id)}')">Remove</button>`}
                  </div>
                </div>`;
              }).join('')}</div>`
            : `<div class="empty-state"><h3>No members yet</h3><p>Add teammates to share this workspace.</p></div>`}
        `;
      }

      if (tabId === 'integrations') {
        if (state.intsLoading) return `<div class="loading-card"><div class="spinner"></div><span>Loading integrations…</span></div>`;
        if (state.intsError) return `<div class="alert alert-error" role="alert">${esc(state.intsError)} <button type="button" class="btn btn-secondary btn-sm" style="margin-left:8px;" onclick="loadSettingsData('integrations')">Retry</button></div>`;
        const visibleInts = state.integrations.filter((it) => !HIDDEN_INTEGRATION_KEYS.has(it.key));
        return visibleInts.length
          ? `<div class="list">${visibleInts.map((it) => {
              const copy = INTEGRATION_COPY[it.key] || { name: it.name, desc: 'Connected workspace tool.' };
              const on = it.status === 'connected';
              return `
                <div class="list-row">
                  <div class="list-row-main">
                    <div class="list-row-title">${esc(copy.name)}</div>
                    <div class="list-row-meta">${esc(copy.desc)}</div>
                  </div>
                  <div class="list-row-actions">
                    <span class="badge ${on ? 'badge-ok' : 'badge-err'}">${on ? 'Connected' : 'Disabled'}</span>
                    ${on
                      ? `<button type="button" class="btn btn-danger btn-sm" onclick="confirmRevokeInt('${esc(it.key)}')">Revoke</button>`
                      : `<button type="button" class="btn btn-secondary btn-sm" onclick="setIntegration('${esc(it.key)}','connected')">Enable</button>`}
                  </div>
                </div>`;
            }).join('')}</div>`
          : `<div class="empty-state"><h3>No integrations found</h3><p>Available workspace tools appear here.</p></div>`;
      }

      if (tabId === 'model-policy') {
        const pol = state.activeWorkspace?.model_policy || {};
        return `
          <form class="card" style="max-width:560px;" onsubmit="saveModelPolicy(event)">
            <h2 class="card-title" style="font-size:16px;">Model &amp; review policy</h2>
            <p class="card-sub">Choose your preferred AI provider and default review rules.</p>
            ${state.policyNotice ? `<div class="alert alert-${esc(state.policyNotice.type)}" role="alert">${esc(state.policyNotice.text)}</div>` : ''}
            <div class="field">
              <label for="pol-provider">Preferred provider</label>
              <select id="pol-provider">
                <option value="auto" ${pol.primary_provider === 'auto' || !pol.primary_provider ? 'selected' : ''}>Automatic (recommended)</option>
                <option value="gemini" ${pol.primary_provider === 'gemini' ? 'selected' : ''}>Google Gemini</option>
                <option value="groq" ${pol.primary_provider === 'groq' ? 'selected' : ''}>Groq</option>
                <option value="openrouter" ${pol.primary_provider === 'openrouter' ? 'selected' : ''}>OpenRouter</option>
                <option value="ollama" ${pol.primary_provider === 'ollama' ? 'selected' : ''}>Local model</option>
              </select>
            </div>
            <div class="field">
              <label for="pol-model">Model name override (optional)</label>
              <input id="pol-model" type="text" placeholder="Leave blank for default model" value="${esc(pol.primary_model || '')}" />
            </div>
            <label class="check-label"><input id="pol-fallback" type="checkbox" ${pol.fallback_enabled !== false ? 'checked' : ''} /><span>Use a backup provider if the preferred one is unavailable</span></label>
            <label class="check-label"><input id="pol-approval" type="checkbox" ${pol.require_approval_for_external !== false ? 'checked' : ''} /><span>Require human approval before sensitive actions</span></label>
            <div class="row" style="margin-top:var(--s4);">
              <button type="submit" class="btn btn-primary" ${state.policySaving ? 'disabled' : ''}>${state.policySaving ? 'Saving…' : 'Save policy'}</button>
            </div>
          </form>
        `;
      }

      if (tabId === 'memory') {
        if (state.memLoading) return `<div class="loading-card"><div class="spinner"></div><span>Loading memory…</span></div>`;
        if (state.memError) return `<div class="alert alert-error" role="alert">${esc(state.memError)} <button type="button" class="btn btn-secondary btn-sm" style="margin-left:8px;" onclick="loadSettingsData('memory')">Retry</button></div>`;
        const notes = state.memory.email_memories || [];
        const strat = state.memory.deep_agent_memories || [];
        if (!notes.length && !strat.length) {
          return `<div class="empty-state"><h3>No saved notes yet</h3><p>Preferences and reminders saved by your teams inside this workspace appear here.</p></div>`;
        }
        return `<div class="list">
          ${notes.slice().reverse().map((n) => `<div class="list-row"><div class="list-row-main"><div class="list-row-title">${esc(n)}</div><div class="list-row-meta">Saved preference</div></div></div>`).join('')}
          ${strat.map((d) => `<div class="list-row"><div class="list-row-main"><div class="list-row-title">${esc(d.key || 'Note')}</div><div class="list-row-meta">Strategy note</div></div></div>`).join('')}
        </div>`;
      }

      if (tabId === 'audit-log') {
        if (state.auditLoading) return `<div class="loading-card"><div class="spinner"></div><span>Loading activity…</span></div>`;
        if (state.auditError) return `<div class="alert alert-error" role="alert">${esc(state.auditError)} <button type="button" class="btn btn-secondary btn-sm" style="margin-left:8px;" onclick="loadSettingsData('audit-log')">Retry</button></div>`;
        return state.auditLogs.length
          ? `<div class="list">${state.auditLogs.map((l) => `
              <div class="list-row">
                <div class="list-row-main">
                  <div class="list-row-title">${esc(ACTION_LABELS[l.action] || l.action)}</div>
                  <div class="list-row-meta">${esc(l.actor)} · ${esc(fmtDateTime(l.created_at))}</div>
                </div>
              </div>`).join('')}</div>`
          : `<div class="empty-state"><h3>No activity recorded yet</h3><p>Important workspace actions appear here automatically.</p></div>`;
      }
      return '';
    }

    function renderSettings() {
      const tabs = allowedSettingsTabs();
      const activeTabObj = tabs.find((t) => t.id === state.settingsTab) || tabs[0];
      return `
        <div class="page-head">
          <div>
            <h1>Settings</h1>
            <p>Manage preferences and access for ${esc(state.activeWorkspace?.name || 'this workspace')}.</p>
          </div>
        </div>
        <div class="subtabs" role="tablist" aria-label="Settings sections">
          ${tabs.map((t) => `<button type="button" class="subtab" role="tab" aria-selected="${t.id === activeTabObj?.id}" onclick="setSettingsTab('${t.id}')">${esc(t.label)}</button>`).join('')}
        </div>
        <div role="tabpanel">${renderSettingsBody(activeTabObj?.id)}</div>
      `;
    }

    /* ---------------- Shell Renderer ---------------- */
    function renderViewContent() {
      if (state.activeView === 'home') return renderHome();
      if (state.activeView === 'new-task') return renderNewTask();
      if (state.activeView === 'teams') return renderTeams();
      if (state.activeView === 'knowledge') return renderKnowledge();
      if (state.activeView === 'history') return renderHistory();
      return renderSettings();
    }

    function renderShell() {
      syncActiveInputs();
      const wsName = state.activeWorkspace?.name || 'Select workspace';
      const userName = state.user?.name || state.user?.email || 'Account';
      const userEmail = state.user?.email || '';
      const roleLabel = ROLE_LABELS[currentRole()] || 'Member';
      const help = VIEW_HELP[state.activeView] || VIEW_HELP.home;

      const navHtml = NAV_ITEMS.map((item) => `
        <button type="button" class="nav-link" ${state.activeView === item.id ? 'aria-current="page"' : ''} onclick="navigate('${item.id}')">
          <span class="nav-icon" aria-hidden="true">${item.icon}</span>
          <span>${esc(item.label)}</span>
        </button>`).join('');

      const wsItemsHtml = state.workspaces.map((w) => `
        <button type="button" class="menu-item ${w.id === state.activeWorkspace?.id ? 'active' : ''}" onclick="switchWorkspace('${esc(w.id)}')">
          <span>${esc(w.name)}</span>
          ${w.id === state.activeWorkspace?.id ? '<span aria-hidden="true">✓</span>' : ''}
        </button>`).join('');

      const hTask = state.historyModalTask;

      document.getElementById('app-root').innerHTML = `
        <div class="app-shell">
          <header class="topbar">
            <div class="topbar-left">
              <div class="topbar-brand-row" style="display:flex;align-items:center;gap:10px;min-width:0;">
                <button type="button" class="icon-btn mobile-menu-btn" aria-label="Toggle navigation" aria-expanded="${state.sidebarOpen}" onclick="toggleSidebar()">☰</button>
                <a href="#home" class="brand" onclick="event.preventDefault();navigate('home')">
                  <img src="/brand/krichvora-mark-dark.svg" alt="" width="24" height="24" />
                  <span class="brand-name">KRICHVORA</span>
                </a>
              </div>
              <div class="menu-wrap ws-menu-wrap">
                <button type="button" class="menu-trigger" aria-haspopup="menu" aria-expanded="${state.openMenu === 'ws'}" aria-label="Switch workspace" onclick="toggleMenu('ws')">
                  <span>${esc(wsName)}</span>
                  <span class="menu-caret" aria-hidden="true">▾</span>
                </button>
                ${state.openMenu === 'ws' ? `
                  <div class="menu-popover" role="menu" aria-label="Workspaces">
                    ${wsItemsHtml}
                    <div class="menu-sep"></div>
                    <button type="button" class="menu-item" onclick="openWsModal()">+ Create workspace</button>
                  </div>` : ''}
              </div>
            </div>
            <div class="topbar-right">
              <button type="button" class="icon-btn" id="help-open-btn" aria-label="Help" aria-expanded="${state.helpOpen}" onclick="toggleHelp()">?</button>
              <div class="menu-wrap">
                <button type="button" class="menu-trigger" aria-haspopup="menu" aria-expanded="${state.openMenu === 'user'}" aria-label="User menu" onclick="toggleMenu('user')">
                  <span>${esc(userName)}</span>
                  <span class="menu-caret" aria-hidden="true">▾</span>
                </button>
                ${state.openMenu === 'user' ? `
                  <div class="menu-popover align-right" role="dialog" aria-label="Account menu">
                    <div class="menu-header">
                      <strong>${esc(userName)}</strong>
                      <span>${esc(userEmail)}</span>
                      <div style="margin-top:6px;"><span class="badge badge-accent">${esc(roleLabel)}</span></div>
                    </div>
                    <div class="menu-sep"></div>
                    <button type="button" class="menu-item danger" onclick="handleSignOut()">Sign out</button>
                  </div>` : ''}
              </div>
            </div>
          </header>

          <div class="shell-body">
            ${state.sidebarOpen ? `<div class="sidebar-backdrop" onclick="closeSidebar()"></div>` : ''}
            <nav class="sidebar ${state.sidebarOpen ? 'open' : ''}" aria-label="Main navigation">
              <div class="sidebar-mobile-head">
                <span class="brand-name" style="font-size:13px;">Menu</span>
                <button type="button" class="icon-btn" aria-label="Close navigation" onclick="closeSidebar()">×</button>
              </div>
              ${navHtml}
            </nav>
            <main class="main-area" id="main-content">${renderViewContent()}</main>
          </div>
          <footer class="site-footer" aria-label="Public information">
            <span>KRICHVORA</span>
            <a href="/about">About &amp; FAQ</a>
            <a href="/privacy">Privacy Policy</a>
            <a href="/terms">Terms</a>
            <a href="/contact">Contact</a>
          </footer>
        </div>

        ${state.helpOpen ? `
          <aside class="help-drawer" role="dialog" aria-label="${esc(help.title)}">
            <div class="help-head"><h2>${esc(help.title)}</h2><button type="button" class="btn btn-ghost btn-sm" id="help-close-btn" aria-label="Close help" onclick="closeHelp()">Close</button></div>
            <p>${esc(help.text)}</p>
            <ul class="help-list">${help.points.map((p) => `<li>${esc(p)}</li>`).join('')}</ul>
          </aside>` : ''}

        ${state.wsModalOpen ? `
          <div class="modal-backdrop" onclick="if(event.target===this)closeWsModal()">
            <div class="modal" role="dialog" aria-modal="true" aria-label="Create workspace">
              <h2>Create workspace</h2>
              <p>Keep documents, teams, and task history separate in a new workspace.</p>
              ${state.wsError ? `<div class="alert alert-error" role="alert">${esc(state.wsError)}</div>` : ''}
              <form onsubmit="handleCreateWorkspace(event)" novalidate>
                <div class="field"><label for="new-ws-name">Workspace name</label><input id="new-ws-name" type="text" placeholder="Enter a workspace name" value="${esc(state.wsDraftName)}" oninput="state.wsDraftName=this.value" required /></div>
                <div class="field"><label for="new-ws-type">Workspace type</label><select id="new-ws-type" onchange="state.wsDraftType=this.value"><option value="business" ${state.wsDraftType === 'business' ? 'selected' : ''}>Business</option><option value="individual" ${state.wsDraftType === 'individual' ? 'selected' : ''}>Personal</option></select></div>
                <div class="modal-actions">
                  <button type="button" class="btn btn-secondary" onclick="closeWsModal()">Cancel</button>
                  <button type="submit" class="btn btn-primary">Create workspace</button>
                </div>
              </form>
            </div>
          </div>` : ''}

        ${state.agentModalOpen ? `
          <div class="modal-backdrop" onclick="if(event.target===this)closeAgentModal()">
            <div class="modal" role="dialog" aria-modal="true" aria-label="Create agent">
              <h2>Create agent</h2>
              <p>Save custom instructions so your workspace can reuse this agent anytime.</p>
              ${state.agentError ? `<div class="alert alert-error" role="alert">${esc(state.agentError)}</div>` : ''}
              <form onsubmit="handleCreateAgent(event)" novalidate>
                <div class="field"><label for="ag-name">Name</label><input id="ag-name" type="text" placeholder="Enter an agent name" value="${esc(state.agentDraft.name)}" oninput="state.agentDraft.name=this.value" required /></div>
                <div class="field"><label for="ag-purpose">One-line purpose</label><input id="ag-purpose" type="text" placeholder="What does this agent help with?" value="${esc(state.agentDraft.purpose)}" oninput="state.agentDraft.purpose=this.value" /></div>
                <div class="field"><label for="ag-instr">Instructions</label><textarea id="ag-instr" placeholder="Describe the tone, steps, and expected result…" oninput="state.agentDraft.instructions=this.value" required>${esc(state.agentDraft.instructions)}</textarea></div>
                <div class="field"><label for="ag-vis">Who can use this agent?</label><select id="ag-vis" onchange="state.agentDraft.visibility=this.value"><option value="private" ${state.agentDraft.visibility === 'private' ? 'selected' : ''}>Only me</option>${['owner', 'admin', 'manager'].includes(currentRole()) ? `<option value="workspace" ${state.agentDraft.visibility === 'workspace' ? 'selected' : ''}>Everyone in workspace</option>` : ''}</select></div>
                <label class="check-label"><input id="ag-kb" type="checkbox" ${state.agentDraft.kb ? 'checked' : ''} onchange="state.agentDraft.kb=this.checked" /><span>Use workspace documents</span></label>
                <label class="check-label"><input id="ag-web" type="checkbox" ${state.agentDraft.web ? 'checked' : ''} onchange="state.agentDraft.web=this.checked" /><span>Allow web search</span></label>
                <label class="check-label"><input id="ag-appr" type="checkbox" ${state.agentDraft.appr ? 'checked' : ''} onchange="state.agentDraft.appr=this.checked" /><span>Require approval before finishing</span></label>
                <div class="modal-actions">
                  <button type="button" class="btn btn-secondary" onclick="closeAgentModal()">Cancel</button>
                  <button type="submit" class="btn btn-primary">Create agent</button>
                </div>
              </form>
            </div>
          </div>` : ''}

        ${state.docModalOpen ? `
          <div class="modal-backdrop" onclick="if(event.target===this)closeDocModal()">
            <div class="modal" role="dialog" aria-modal="true" aria-label="Add document">
              <h2>Add document</h2>
              <p>Upload a text file or paste content into this workspace's knowledge library.</p>
              ${state.docError ? `<div class="alert alert-error" role="alert">${esc(state.docError)}</div>` : ''}
              <form onsubmit="handleAddDoc(event)" novalidate>
                <div class="field"><label for="doc-title">Title</label><input id="doc-title" type="text" placeholder="Enter a document title" value="${esc(state.docDraftTitle)}" oninput="state.docDraftTitle=this.value" required /></div>
                <div class="field"><label for="doc-type">Document type</label><select id="doc-type" onchange="state.docDraftType=this.value"><option value="markdown" ${state.docDraftType === 'markdown' ? 'selected' : ''}>Document</option><option value="policy" ${state.docDraftType === 'policy' ? 'selected' : ''}>Policy</option><option value="notes" ${state.docDraftType === 'notes' ? 'selected' : ''}>Notes</option><option value="text" ${state.docDraftType === 'text' ? 'selected' : ''}>Plain text</option></select></div>
                <div class="field"><label for="doc-file">Upload file (optional)</label><input id="doc-file" type="file" accept=".txt,.md,.csv,.json" onchange="handleDocFile(event)" /></div>
                <div class="field"><label for="doc-content">Content</label><textarea id="doc-content" placeholder="Paste text here or upload a file above…" oninput="state.docDraftContent=this.value" required>${esc(state.docDraftContent)}</textarea></div>
                <div class="modal-actions">
                  <button type="button" class="btn btn-secondary" onclick="closeDocModal()">Cancel</button>
                  <button type="submit" class="btn btn-primary">Save document</button>
                </div>
              </form>
            </div>
          </div>` : ''}

        ${state.memberModalOpen ? `
          <div class="modal-backdrop" onclick="if(event.target===this)closeMemberModal()">
            <div class="modal" role="dialog" aria-modal="true" aria-label="Add member">
              <h2>Add member</h2>
              <p>Grant access to this workspace and choose their role.</p>
              ${state.memberError ? `<div class="alert alert-error" role="alert">${esc(state.memberError)}</div>` : ''}
              <form onsubmit="handleAddMember(event)" novalidate>
                <div class="field"><label for="mem-name">Name</label><input id="mem-name" type="text" placeholder="Enter full name" value="${esc(state.memberDraft.name)}" oninput="state.memberDraft.name=this.value" required /></div>
                <div class="field"><label for="mem-email">Email address</label><input id="mem-email" type="email" placeholder="teammate@company.com" value="${esc(state.memberDraft.email)}" oninput="state.memberDraft.email=this.value" required /></div>
                <div class="field"><label for="mem-role">Role</label><select id="mem-role" onchange="state.memberDraft.role=this.value"><option value="member" ${state.memberDraft.role === 'member' ? 'selected' : ''}>Member</option><option value="reviewer" ${state.memberDraft.role === 'reviewer' ? 'selected' : ''}>Reviewer</option><option value="manager" ${state.memberDraft.role === 'manager' ? 'selected' : ''}>Manager</option><option value="admin" ${state.memberDraft.role === 'admin' ? 'selected' : ''}>Admin</option></select></div>
                <div class="modal-actions">
                  <button type="button" class="btn btn-secondary" onclick="closeMemberModal()">Cancel</button>
                  <button type="submit" class="btn btn-primary">Add member</button>
                </div>
              </form>
            </div>
          </div>` : ''}

        ${hTask ? `
          <div class="modal-backdrop" onclick="if(event.target===this)closeHistoryDetail()">
            <div class="modal modal-wide" role="dialog" aria-modal="true" aria-label="Task result">
              <div class="row-between" style="margin-bottom:var(--s3);">
                <div>
                  <h2 style="margin:0 0 4px;">${esc(hTask.title)}</h2>
                  <div style="font-size:12.5px;color:var(--text-muted);">${esc(fmtDateTime(hTask.created_at))} · ${esc(hTask.agent_name)}</div>
                </div>
                ${statusBadge(hTask.status)}
              </div>
              <div class="result-box">${hTask.output_text ? renderMarkdown(hTask.output_text) : '<p style="color:var(--text-muted);">No output text recorded for this task.</p>'}</div>
              <div class="modal-actions" style="justify-content:space-between;">
                <div class="row">
                  ${hTask.output_text ? `<button type="button" class="btn btn-secondary btn-sm" onclick="copyText(state.historyModalTask.output_text)">Copy</button>` : ''}
                  ${hTask.output_text ? `<button type="button" class="btn btn-secondary btn-sm" onclick="exportMissionFile('${esc(hTask.id)}','md')">Export .md</button>` : ''}
                  ${hTask.status === 'awaiting_approval' ? `<button type="button" class="btn btn-secondary btn-sm" onclick="const id=state.historyModalTask.id;closeHistoryDetail();openTaskInRunner(id)">Review approval</button>` : ''}
                </div>
                <button type="button" class="btn btn-primary btn-sm" onclick="closeHistoryDetail()">Close</button>
              </div>
            </div>
          </div>` : ''}

        ${state.confirmModal ? `
          <div class="modal-backdrop" onclick="if(event.target===this)closeConfirm()">
            <div class="modal" role="dialog" aria-modal="true" aria-label="${esc(state.confirmModal.title)}">
              <h2>${esc(state.confirmModal.title)}</h2>
              <p>${esc(state.confirmModal.text)}</p>
              <div class="modal-actions">
                <button type="button" class="btn btn-secondary" onclick="closeConfirm()">Cancel</button>
                <button type="button" class="btn btn-danger" onclick="runConfirm()">${esc(state.confirmModal.confirmLabel || 'Confirm')}</button>
              </div>
            </div>
          </div>` : ''}
      `;
    }

    /* ---------------- Actions ---------------- */
    function startFromHome(ev) {
      ev.preventDefault();
      const inp = document.getElementById('home-task-input');
      const val = (inp ? inp.value : state.homeTaskInput || '').trim();
      if (val) state.task.objective = val;
      state.homeTaskInput = '';
      if (inp) inp.value = '';
      navigate('new-task');
      if (val) runTask(new Event('submit'));
    }
    function useExampleTask(idx) {
      state.homeTaskInput = EXAMPLE_TASKS[idx] || '';
      const inp = document.getElementById('home-task-input');
      if (inp) { inp.value = state.homeTaskInput; inp.focus(); }
    }
    function useTeam(agentId) {
      state.task.agentRef = agentId;
      navigate('new-task');
      setTimeout(() => document.getElementById('task-objective')?.focus(), 30);
    }
    function resetTask() {
      state.task = { objective: '', format: 'report', agentRef: 'auto', requireApproval: false, advancedOpen: false, id: null, status: 'idle', stage: 0, output: '', sources: [], error: '', approvalReason: '', approvalNote: '', deciding: false };
      renderShell();
      document.getElementById('task-objective')?.focus();
    }

    async function runTask(ev) {
      if (ev && typeof ev.preventDefault === 'function') ev.preventDefault();
      if (state.task.status === 'running') return;
      syncActiveInputs();
      const objective = (state.task.objective || '').trim();
      if (!objective) { state.task.error = 'Please describe the task first.'; renderShell(); document.getElementById('task-objective')?.focus(); return; }
      state.task.error = ''; state.task.status = 'running'; state.task.stage = 1; state.task.output = ''; state.task.sources = []; state.task.id = null;
      renderShell();
      try {
        const headers = { 'Content-Type': 'application/json' };
        if (state.token) headers['Authorization'] = `Bearer ${state.token}`;
        if (state.activeWorkspace?.id) headers['X-Workspace-Id'] = state.activeWorkspace.id;
        const resp = await fetch('/api/missions/stream', {
          method: 'POST', headers,
          body: JSON.stringify({ objective, deliverable_type: state.task.format, agent_ref: state.task.agentRef, require_approval: state.task.requireApproval }),
        });
        if (resp.status === 401) { redirectExpiredSession(); return; }
        if (!resp.ok) { const d = await resp.json().catch(() => ({})); throw new Error(d.error || 'Could not start this task.'); }

        const reader = resp.body.getReader(); const dec = new TextDecoder(); let buf = '';
        while (true) {
          const { value, done } = await reader.read(); if (done) break;
          buf += dec.decode(value, { stream: true });
          const frames = buf.split('\n\n'); buf = frames.pop() || '';
          for (const frame of frames) {
            let evName = 'message', dataStr = '';
            for (const line of frame.split('\n')) {
              if (line.startsWith('event:')) evName = line.slice(6).trim();
              else if (line.startsWith('data:')) dataStr += line.slice(5).trim();
            }
            if (!dataStr) continue;
            const d = JSON.parse(dataStr);
            if (evName === 'start') { state.task.id = d.mission_id; }
            else if (evName === 'step') {
              const n = Number(d.stage_num || 1);
              state.task.stage = n <= 3 ? 1 : (n <= 5 ? 2 : (n === 6 ? 3 : (n === 7 ? 4 : 5)));
            } else if (evName === 'output') {
              state.task.output = d.text || ''; state.task.sources = d.sources || [];
            } else if (evName === 'approval_required') {
              state.task.status = 'awaiting_approval'; state.task.stage = 4; state.task.approvalReason = d.reason || ''; state.task.approvalNote = '';
            } else if (evName === 'error') {
              state.task.status = 'failed'; state.task.error = d.message || 'Task failed.';
            } else if (evName === 'done') {
              state.task.status = d.status || 'completed';
              if (state.task.status === 'completed') state.task.stage = 5;
            }
            renderShell();
          }
        }
        if (state.task.status === 'completed') showToast('Task completed.');
      } catch (err) {
        if (!err.handled) { state.task.status = 'failed'; state.task.error = err.message; renderShell(); }
      }
    }

    async function decideActiveTask(decision) {
      if (!state.task.id || state.task.deciding) return;
      syncActiveInputs();
      state.task.deciding = true; renderShell();
      try {
        const u = await api(`/api/missions/${encodeURIComponent(state.task.id)}/decision`, { method: 'POST', body: JSON.stringify({ decision, note: state.task.approvalNote }) });
        state.task.status = u.status; state.task.output = u.output_text || state.task.output;
        state.task.stage = u.status === 'completed' ? 5 : 4; state.task.approvalNote = '';
        showToast(u.status === 'completed' ? 'Task approved.' : 'Task rejected.');
      } catch (err) { if (!err.handled) showToast(err.message, true); }
      state.task.deciding = false; renderShell();
    }

    async function cancelActiveTask() {
      if (!state.task.id) return;
      try {
        await api(`/api/missions/${encodeURIComponent(state.task.id)}/cancel`, { method: 'POST' });
        state.task.status = 'cancelled'; showToast('Task cancelled.'); renderShell();
      } catch (err) { if (!err.handled) showToast(err.message, true); }
    }

    async function openTaskInRunner(mid) {
      try {
        const m = await api(`/api/missions/${encodeURIComponent(mid)}`);
        state.task = {
          objective: m.objective || '', format: normalizeFormat(m.deliverable_type), agentRef: m.agent_ref || 'auto',
          requireApproval: false, advancedOpen: false, id: m.id, status: m.status, stage: m.status === 'completed' ? 5 : (m.status === 'awaiting_approval' ? 4 : 2),
          output: m.output_text || '', sources: m.sources || [], error: '',
          approvalReason: m.pending_approval?.reason || '', approvalNote: '', deciding: false,
        };
        navigate('new-task');
      } catch (err) { if (!err.handled) showToast(err.message, true); }
    }

    async function openHistoryDetail(mid) {
      try {
        const m = await api(`/api/missions/${encodeURIComponent(mid)}`);
        state.historyModalTask = m; renderShell();
      } catch (err) { if (!err.handled) showToast(err.message, true); }
    }
    function closeHistoryDetail() { state.historyModalTask = null; renderShell(); }

    function copyText(text) {
      if (!text) return;
      navigator.clipboard?.writeText(text).then(() => showToast('Copied to clipboard.'), () => showToast('Could not copy.', true));
    }

    /* Teams */
    function openAgentModal() {
      state.agentError = null;
      state.agentDraft = { name: '', purpose: '', instructions: '', visibility: 'private', kb: true, web: true, appr: false };
      state.agentModalOpen = true; renderShell(); document.getElementById('ag-name')?.focus();
    }
    function closeAgentModal() { state.agentModalOpen = false; state.agentError = null; renderShell(); }
    async function handleCreateAgent(ev) {
      ev.preventDefault();
      const name = (state.agentDraft.name || document.getElementById('ag-name')?.value || '').trim();
      const purpose = (state.agentDraft.purpose || document.getElementById('ag-purpose')?.value || '').trim();
      const instructions = (state.agentDraft.instructions || document.getElementById('ag-instr')?.value || '').trim();
      if (!name || !instructions) { state.agentError = 'Name and instructions are required.'; renderShell(); document.getElementById(!name ? 'ag-name' : 'ag-instr')?.focus(); return; }
      const tools = [];
      if (state.agentDraft.kb) tools.push('knowledge_base');
      if (state.agentDraft.web) tools.push('web_search');
      try {
        await api('/api/agents', { method: 'POST', body: JSON.stringify({ name, purpose: purpose || name, instructions, visibility: state.agentDraft.visibility || 'private', knowledge_enabled: !!state.agentDraft.kb, require_approval: !!state.agentDraft.appr, tools }) });
        state.agentModalOpen = false; await loadAgents(); showToast('Agent created.');
      } catch (err) { if (!err.handled) { state.agentError = err.message; renderShell(); } }
    }
    function confirmDeleteAgent(id) {
      const ag = (state.agents.custom || []).find((a) => a.id === id);
      const name = ag?.name || 'this agent';
      requestConfirm({
        title: 'Delete agent?',
        text: `“${name}” will be permanently removed from this workspace.`,
        confirmLabel: 'Delete',
        onConfirm: async () => {
          try { await api(`/api/agents/${encodeURIComponent(id)}`, { method: 'DELETE' }); await loadAgents(); showToast('Agent deleted.'); }
          catch (err) { if (!err.handled) showToast(err.message, true); }
        },
      });
    }

    /* Knowledge */
    function onDocFilterInput(val) {
      state.docFilter = val;
      const wrap = document.getElementById('kb-doc-list-wrap');
      if (!wrap) return;
      const f = val.trim().toLowerCase();
      const filtered = f ? state.docs.filter((d) => `${d.title} ${d.source_type}`.toLowerCase().includes(f)) : state.docs;
      wrap.innerHTML = filtered.length
        ? `<div class="list">${filtered.map((d) => `<div class="list-row"><div class="list-row-main"><div class="list-row-title">${esc(d.title)}</div><div class="list-row-meta">${esc(DOC_TYPE_LABELS[d.source_type] || 'Document')} · Added ${esc(fmtDate(d.indexed_at))}</div></div><div class="list-row-actions">${canManageKnowledge() ? `<button type="button" class="btn btn-danger btn-sm" onclick="confirmDeleteDoc('${esc(d.id)}')">Remove</button>` : ''}</div></div>`).join('')}</div>`
        : `<div class="empty-state"><h2>${f ? 'No documents match your filter' : 'No documents yet'}</h2><p>${f ? 'Try another search term.' : 'Add policies, guides, or notes so teams can use them.'}</p></div>`;
    }
    async function runKnowledgeSearch(ev) {
      ev.preventDefault();
      const q = (state.docFilter || '').trim();
      if (!q) { clearKnowledgeSearch(); return; }
      state.docSearching = true; state.docSearchQuery = q; renderShell();
      try {
        const r = await api('/api/knowledge/search', { method: 'POST', body: JSON.stringify({ query: q }) });
        state.docSearchResults = r.results || [];
      } catch (err) { if (!err.handled) showToast(err.message, true); }
      state.docSearching = false; renderShell();
    }
    function clearKnowledgeSearch() { state.docFilter = ''; state.docSearchResults = null; state.docSearchQuery = ''; renderShell(); }
    function openDocModal() { state.docError = null; state.docDraftTitle = ''; state.docDraftContent = ''; state.docDraftType = 'markdown'; state.docModalOpen = true; renderShell(); document.getElementById('doc-title')?.focus(); }
    function closeDocModal() { state.docModalOpen = false; state.docError = null; renderShell(); }
    function handleDocFile(ev) {
      const f = ev.target.files?.[0]; if (!f) return;
      if (!state.docDraftTitle) state.docDraftTitle = f.name;
      const reader = new FileReader();
      reader.onload = () => {
        state.docDraftContent = String(reader.result || '');
        const ti = document.getElementById('doc-title'); const co = document.getElementById('doc-content');
        if (ti) ti.value = state.docDraftTitle; if (co) co.value = state.docDraftContent;
      };
      reader.readAsText(f);
    }
    async function handleAddDoc(ev) {
      ev.preventDefault();
      const title = (state.docDraftTitle || document.getElementById('doc-title')?.value || '').trim();
      const content = (state.docDraftContent || document.getElementById('doc-content')?.value || '').trim();
      const source_type = state.docDraftType || document.getElementById('doc-type')?.value || 'markdown';
      if (!title || !content) { state.docError = 'Title and content are required.'; renderShell(); return; }
      try {
        await api('/api/knowledge', { method: 'POST', body: JSON.stringify({ title, content, source_type }) });
        state.docModalOpen = false; state.docDraftTitle = ''; state.docDraftContent = '';
        await loadDocs(); showToast('Document added.');
      } catch (err) { if (!err.handled) { state.docError = err.message; renderShell(); } }
    }
    function confirmDeleteDoc(id) {
      const doc = state.docs.find((d) => d.id === id);
      const title = doc?.title || 'this document';
      requestConfirm({
        title: 'Remove document?',
        text: `“${title}” will be removed from this workspace. Teams will no longer use it.`,
        confirmLabel: 'Remove',
        onConfirm: async () => {
          try { await api(`/api/knowledge/${encodeURIComponent(id)}`, { method: 'DELETE' }); await loadDocs(); showToast('Document removed.'); }
          catch (err) { if (!err.handled) showToast(err.message, true); }
        },
      });
    }

    /* Settings */
    function openMemberModal() { state.memberError = null; state.memberDraft = { name: '', email: '', role: 'member' }; state.memberModalOpen = true; renderShell(); document.getElementById('mem-name')?.focus(); }
    function closeMemberModal() { state.memberModalOpen = false; state.memberError = null; renderShell(); }
    async function handleAddMember(ev) {
      ev.preventDefault();
      const name = (state.memberDraft.name || document.getElementById('mem-name')?.value || '').trim();
      const email = (state.memberDraft.email || document.getElementById('mem-email')?.value || '').trim();
      const role = state.memberDraft.role || document.getElementById('mem-role')?.value || 'member';
      if (!name || !email.includes('@')) { state.memberError = 'Please enter a name and valid email.'; renderShell(); document.getElementById(!name ? 'mem-name' : 'mem-email')?.focus(); return; }
      try {
        await api('/api/members', { method: 'POST', body: JSON.stringify({ name, email, role }) });
        state.memberModalOpen = false; await loadSettingsData('members'); showToast('Member added.');
      } catch (err) { if (!err.handled) { state.memberError = err.message; renderShell(); } }
    }
    async function changeMemberRole(id, role) {
      try { await api(`/api/members/${encodeURIComponent(id)}/role`, { method: 'PATCH', body: JSON.stringify({ role }) }); await loadSettingsData('members'); showToast('Role updated.'); }
      catch (err) { if (!err.handled) showToast(err.message, true); }
    }
    function confirmRemoveMember(id) {
      const m = state.members.find((x) => x.id === id);
      const name = m?.name || 'This member';
      requestConfirm({
        title: 'Remove member?',
        text: `${name} will lose access to this workspace.`,
        confirmLabel: 'Remove',
        onConfirm: async () => {
          try { await api(`/api/members/${encodeURIComponent(id)}`, { method: 'DELETE' }); await loadSettingsData('members'); showToast('Member removed.'); }
          catch (err) { if (!err.handled) showToast(err.message, true); }
        },
      });
    }
    function confirmRevokeInt(key) {
      const copy = INTEGRATION_COPY[key];
      const it = state.integrations.find((x) => x.key === key);
      const name = copy?.name || it?.name || 'this integration';
      requestConfirm({
        title: 'Revoke integration?',
        text: `Teams in this workspace will no longer be able to use ${name} until you enable it again.`,
        confirmLabel: 'Revoke',
        onConfirm: () => setIntegration(key, 'revoked'),
      });
    }
    async function setIntegration(key, status) {
      try {
        await api(`/api/integrations/${encodeURIComponent(key)}`, { method: 'PATCH', body: JSON.stringify({ status }) });
        await loadSettingsData('integrations');
        showToast(status === 'connected' ? 'Integration enabled.' : 'Integration revoked.');
      } catch (err) { if (!err.handled) showToast(err.message, true); }
    }
    async function saveModelPolicy(ev) {
      ev.preventDefault(); state.policySaving = true; state.policyNotice = null; renderShell();
      const payload = {
        primary_provider: document.getElementById('pol-provider')?.value || 'auto',
        primary_model: (document.getElementById('pol-model')?.value || '').trim(),
        fallback_enabled: !!document.getElementById('pol-fallback')?.checked,
        require_approval_for_external: !!document.getElementById('pol-approval')?.checked,
      };
      try {
        const r = await api('/api/workspaces/policy', { method: 'PATCH', body: JSON.stringify(payload) });
        if (state.activeWorkspace) state.activeWorkspace.model_policy = r.model_policy;
        state.policyNotice = { type: 'ok', text: 'Policy saved.' };
      } catch (err) { if (!err.handled) state.policyNotice = { type: 'error', text: err.message }; }
      state.policySaving = false; renderShell();
    }

    /* Shared Controls */
    function toggleMenu(name) { state.openMenu = state.openMenu === name ? null : name; state.exportMenuOpen = false; renderShell(); }
    function toggleSidebar() { state.sidebarOpen = !state.sidebarOpen; state.openMenu = null; renderShell(); }
    function closeSidebar() { state.sidebarOpen = false; renderShell(); }
    function toggleHelp() { if (state.helpOpen) { closeHelp(); return; } state.lastFocus = document.activeElement; state.helpOpen = true; state.openMenu = null; renderShell(); document.getElementById('help-close-btn')?.focus(); }
    function closeHelp() { state.helpOpen = false; renderShell(); (document.getElementById('help-open-btn') || state.lastFocus)?.focus?.(); }
    function switchWorkspace(id) {
      const target = state.workspaces.find((w) => w.id === id); if (!target) return;
      state.activeWorkspace = target; localStorage.setItem(WS_KEY, target.id);
      state.openMenu = null; state.helpOpen = false; state.docSearchResults = null; state.docFilter = '';
      const tabs = allowedSettingsTabs();
      if (!tabs.some((t) => t.id === state.settingsTab)) state.settingsTab = tabs[0]?.id || 'memory';
      renderShell(); loadViewData(state.activeView); showToast(`Switched to ${target.name}.`);
    }
    function openWsModal() { state.openMenu = null; state.wsError = null; state.wsDraftName = ''; state.wsDraftType = 'business'; state.wsModalOpen = true; renderShell(); document.getElementById('new-ws-name')?.focus(); }
    function closeWsModal() { state.wsModalOpen = false; state.wsError = null; renderShell(); }
    async function handleCreateWorkspace(ev) {
      ev.preventDefault();
      const name = (state.wsDraftName || document.getElementById('new-ws-name')?.value || '').trim();
      const type = state.wsDraftType || document.getElementById('new-ws-type')?.value || 'business';
      if (!name) { state.wsError = 'Please enter a workspace name.'; renderShell(); document.getElementById('new-ws-name')?.focus(); return; }
      try {
        const ws = await api('/api/workspaces', { method: 'POST', body: JSON.stringify({ name, type }) });
        localStorage.setItem(WS_KEY, ws.id); state.wsModalOpen = false; state.wsError = null;
        await loadWorkspacesAndRender(); showToast(`Created workspace: ${ws.name}.`);
      } catch (err) { if (!err.handled) { state.wsError = err.message; renderShell(); } }
    }
    function requestConfirm(opts) { state.confirmModal = opts; renderShell(); }
    function closeConfirm() { state.confirmModal = null; renderShell(); }
    async function runConfirm() { const fn = state.confirmModal?.onConfirm; state.confirmModal = null; renderShell(); if (typeof fn === 'function') await fn(); }
    async function handleSignOut() {
      state.openMenu = null;
      try { await api('/api/auth/logout', { method: 'DELETE' }, { skipAuthRedirect: true }); } catch {}
      clearSession({ type: 'ok', text: 'You have been signed out.' }); state.authMode = 'login'; renderAccess();
    }

    document.addEventListener('click', (e) => {
      if ((state.openMenu || state.exportMenuOpen) && !e.target.closest('.menu-wrap')) {
        state.openMenu = null; state.exportMenuOpen = false; renderShell();
      }
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (state.confirmModal) { closeConfirm(); return; }
        if (state.historyModalTask) { closeHistoryDetail(); return; }
        if (state.memberModalOpen) { closeMemberModal(); return; }
        if (state.docModalOpen) { closeDocModal(); return; }
        if (state.agentModalOpen) { closeAgentModal(); return; }
        if (state.wsModalOpen) { closeWsModal(); return; }
        if (state.openMenu || state.exportMenuOpen) { state.openMenu = null; state.exportMenuOpen = false; renderShell(); return; }
        if (state.helpOpen) { closeHelp(); return; }
        if (state.sidebarOpen) { closeSidebar(); return; }
      }
    });

    async function boot() {
      if (!state.token) { renderAccess(); return; }
      try { await loadWorkspacesAndRender(); }
      catch (err) {
        clearSession(null);
        state.authMode = 'login';
        renderAccess();
      }
    }

    boot();
  </script>
</body>
</html>
"""
