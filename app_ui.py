"""KRICHVORA — Unified AI Workforce Platform Console (Phase 1 + Phase 2 + Phase 3).

Design & UX highlights:
  - Fixed page-level vertical scrolling (no nested scroll traps, no global smooth-scroll lock)
  - Subtle, GPU-accelerated multi-layer parallax scrolling (brand-compliant charcoal,
    metallic silver, and selective violet orbital motif; respects prefers-reduced-motion)
  - Clean, scannable layout with simple English summaries on every surface
  - Interactive right-side Tool Inspector drawer: click any tool, workflow, agent,
    graph, stage, integration, dataset, memory store, or validation item to see
    what it is, how it works, what it provides, permissions, and a quick action
  - Preserves 100% of Phase 1, Phase 2, Free Datasets, Live Connectors, and Phase 3
    Market Validation features, IDs, endpoints, and RBAC/tenant isolation
"""

from ui_effects import TUBES_CSS, TUBES_HTML, TUBES_SCRIPT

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
      --bg-hover: #181c28;
      --bg-input: #0a0c12;
      --border: rgba(226, 232, 240, 0.10);
      --border-strong: rgba(226, 232, 240, 0.22);
      --silver-light: #f8fafc;
      --silver-mid: #cbd5e1;
      --silver-dark: #94a3b8;
      --violet: #8b5cf6;
      --violet-strong: #7c3aed;
      --violet-text: #c4b5fd;
      --violet-soft: rgba(139, 92, 246, 0.13);
      --violet-border: rgba(167, 139, 250, 0.38);
      --text: #f4f4f6;
      --text-secondary: #cbd5e1;
      --text-muted: #94a3b8;
      --ok: #4ade80;
      --ok-bg: rgba(22, 163, 74, 0.13);
      --ok-border: rgba(74, 222, 128, 0.32);
      --warn: #fbbf24;
      --warn-bg: rgba(217, 119, 6, 0.13);
      --warn-border: rgba(251, 191, 36, 0.36);
      --err: #f87171;
      --err-bg: rgba(220, 38, 38, 0.13);
      --err-border: rgba(248, 113, 113, 0.34);
      --radius-lg: 14px;
      --radius-md: 9px;
      --topbar-h: 98px;
      --insp-w: 388px;
    }

    *, *::before, *::after { box-sizing: border-box; }
    html {
      color-scheme: dark;
      overflow-x: clip;
      overflow-y: auto;
      background: var(--bg);
    }
    body {
      margin: 0;
      min-height: 100vh;
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      color: var(--text);
      background: transparent;
      line-height: 1.5;
      overflow-x: clip;
      -webkit-font-smoothing: antialiased;
    }

    ::-webkit-scrollbar { width: 9px; height: 9px; }
    ::-webkit-scrollbar-track { background: var(--bg); }
    ::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, 0.28); border-radius: 9999px; border: 2px solid var(--bg); }
    ::-webkit-scrollbar-thumb:hover { background: rgba(148, 163, 184, 0.48); }

    @keyframes step-in { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes pulse-soft { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }

    /* Multi-Layer Parallax Backdrop (GPU accelerated, pointer-events: none) */
    .parallax-bg {
      position: fixed;
      inset: 0;
      z-index: 0;
      pointer-events: none;
      overflow: hidden;
      background: var(--bg);
    }
    .px-layer {
      position: absolute;
      inset: -12% -6%;
      will-change: transform;
      transform: translate3d(0, 0, 0);
    }
    .px-glow {
      background:
        radial-gradient(ellipse 52% 40% at 78% 12%, rgba(124, 58, 237, 0.14), transparent 72%),
        radial-gradient(ellipse 46% 36% at 16% 58%, rgba(56, 189, 248, 0.05), transparent 70%),
        radial-gradient(ellipse 54% 42% at 68% 92%, rgba(139, 92, 246, 0.09), transparent 72%);
    }
    .px-grid {
      background-image:
        linear-gradient(rgba(226, 232, 240, 0.028) 1px, transparent 1px),
        linear-gradient(90deg, rgba(226, 232, 240, 0.028) 1px, transparent 1px);
      background-size: 72px 72px;
      mask-image: linear-gradient(180deg, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0.35) 55%, rgba(0,0,0,0.75) 100%);
      -webkit-mask-image: linear-gradient(180deg, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0.35) 55%, rgba(0,0,0,0.75) 100%);
    }
    .px-orbits svg {
      position: absolute;
      top: 18%;
      right: -140px;
      width: 980px;
      height: 520px;
      opacity: 0.30;
    }

    /* App Shell wraps scrolling content above parallax layers */
    .app-shell {
      position: relative;
      z-index: 2;
      min-height: 100vh;
      width: 100%;
      max-width: 100%;
      display: flex;
      flex-direction: column;
      overflow-x: clip;
    }
    .shell-body {
      flex: 1;
      display: flex;
      min-width: 0;
      width: 100%;
      max-width: 100%;
      position: relative;
    }
    .app-sidebar {
      width: 224px;
      flex-shrink: 0;
      background: rgba(14, 16, 23, 0.96);
      border-right: 1px solid var(--border);
      padding: 16px 10px;
      display: flex;
      flex-direction: column;
      gap: 3px;
      position: sticky;
      top: var(--topbar-h);
      height: calc(100vh - var(--topbar-h));
      overflow-y: auto;
    }
    .sidebar-mobile-head {
      display: none;
      align-items: center;
      justify-content: space-between;
      padding: 0 6px 12px;
      margin-bottom: 8px;
      border-bottom: 1px solid var(--border);
    }
    .sidebar-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.62);
      z-index: 74;
    }
    .sidebar-backdrop.open, body.sidebar-open .sidebar-backdrop { display: block; }
    .btn.mobile-menu-btn, .mobile-menu-btn { display: none; }
    #sidebar-close-btn { min-width: 40px; min-height: 40px; font-size: 18px; line-height: 1; padding: 0; position: relative; z-index: 2; touch-action: manipulation; }
    .content-col {
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
      width: 100%;
      max-width: 100%;
      transition: padding-right 0.24s cubic-bezier(0.22, 1, 0.36, 1);
    }
    body.inspector-open .content-col {
      padding-right: var(--insp-w);
    }

    .wordmark-text {
      font-weight: 600;
      letter-spacing: 0.2em;
      text-transform: uppercase;
      line-height: 1;
      background: linear-gradient(180deg, var(--silver-light) 0%, var(--silver-mid) 52%, var(--silver-dark) 100%);
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
    }

    /* Compact Sticky Header + Scroll Progress Hairline */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 50;
      background: rgba(7, 8, 12, 0.90);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
    }
    .topbar-inner {
      max-width: 1360px;
      margin: 0 auto;
      padding: 10px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      flex-wrap: wrap;
    }
    .brand-link { display: inline-flex; align-items: center; gap: 9px; text-decoration: none; }
    .brand-link .wordmark-text { font-size: 14.5px; }
    .ws-controls { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .ws-select {
      background: var(--bg-surface);
      color: var(--text);
      border: 1px solid var(--border-strong);
      border-radius: 8px;
      padding: 6px 10px;
      font-size: 12.5px;
      font-family: inherit;
      width: auto;
      max-width: 100%;
    }
    .vtab {
      width: 100%;
      display: flex;
      align-items: center;
      gap: 9px;
      border: none;
      background: transparent;
      color: var(--text-secondary);
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 500;
      padding: 10px 12px;
      border-radius: 8px;
      cursor: pointer;
      white-space: nowrap;
      text-align: left;
      position: relative;
      transition: color 0.14s, background-color 0.14s;
    }
    .vtab:hover { color: var(--silver-light); background: rgba(255, 255, 255, 0.04); }
    .vtab.active { color: var(--silver-light); background: var(--violet-soft); }
    .vtab.active::before {
      content: '';
      position: absolute;
      left: 0;
      top: 7px;
      bottom: 7px;
      width: 3px;
      border-radius: 0 3px 3px 0;
      background: var(--violet);
    }
    .scroll-progress { display: none; }
    .scroll-progress-bar { display: none; }

    /* Main Layout — One dedicated view at a time */
    main {
      flex: 1;
      width: 100%;
      max-width: 1240px;
      min-width: 0;
      margin: 0 auto;
      padding: 26px 24px 48px;
    }
    .view {
      display: none;
      min-width: 0;
      max-width: 100%;
    }
    .view.active {
      display: block;
      animation: step-in 0.18s ease;
    }
    .scroll-cue { display: none; }
    .inspector-drawer { max-width: 100vw; }
    .md-hr { border: none; border-top: 1px solid var(--border); margin: 14px 0; }

    /* Buttons & Badges */
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      border-radius: 8px;
      font-family: inherit;
      font-weight: 500;
      font-size: 13px;
      border: 1px solid transparent;
      cursor: pointer;
      text-decoration: none;
      white-space: nowrap;
      padding: 8px 14px;
      transition: background-color 0.15s, border-color 0.15s, transform 0.12s;
    }
    .btn:active:not(:disabled) { transform: scale(0.985); }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .btn-primary { background: var(--silver-light); color: #07080c; }
    .btn-primary:hover:not(:disabled) { background: #e2e8f0; }
    .btn-accent { background: var(--violet-strong); color: #fff; }
    .btn-accent:hover:not(:disabled) { background: var(--violet); }
    .btn-outline { background: rgba(19, 22, 32, 0.55); color: var(--text); border-color: var(--border-strong); }
    .btn-outline:hover:not(:disabled) { background: rgba(255,255,255,0.06); border-color: var(--silver-mid); }
    .btn-outline.active { border-color: var(--violet-border); background: var(--violet-soft); color: var(--violet-text); }
    .btn-danger { background: var(--err-bg); color: var(--err); border-color: var(--err-border); }
    .btn-sm { padding: 6px 11px; font-size: 12px; }
    .btn-lg { padding: 11px 20px; font-size: 13.5px; font-weight: 600; }

    .badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 9999px;
      font-size: 11px;
      font-weight: 500;
      line-height: 1.2;
      background: var(--bg-surface);
      border: 1px solid var(--border);
      color: var(--text-secondary);
    }
    .badge.ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .badge.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .badge.violet { background: var(--violet-soft); border-color: var(--violet-border); color: var(--violet-text); }
    .badge.err { background: var(--err-bg); border-color: var(--err-border); color: var(--err); }
    .dot { width: 6px; height: 6px; border-radius: 9999px; background: currentColor; flex-shrink: 0; }
    .dot.pulse { animation: pulse-soft 1.6s ease-in-out infinite; }

    /* Typography & Surfaces */
    .eyebrow {
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.13em;
      color: var(--violet-text);
      margin-bottom: 6px;
    }
    .page-title {
      font-size: 28px;
      font-weight: 600;
      letter-spacing: -0.025em;
      margin: 0 0 6px;
      color: var(--silver-light);
      overflow-wrap: break-word;
    }
    .page-sub {
      font-size: 13.5px;
      color: var(--text-muted);
      margin: 0 0 20px;
      max-width: 680px;
      width: 100%;
      line-height: 1.55;
      overflow-wrap: break-word;
    }
    .section-block { margin-top: 26px; }
    .section-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      gap: 14px;
      margin-bottom: 14px;
      flex-wrap: wrap;
    }
    .section-head h3 { margin: 0; font-size: 20px; font-weight: 600; color: var(--silver-light); letter-spacing: -0.02em; }
    .section-hint { font-size: 12px; color: var(--text-muted); }

    .card {
      background: rgba(14, 16, 23, 0.88);
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 20px 22px;
    }
    .card h3 { font-size: 15.5px; font-weight: 600; margin: 0 0 6px; color: var(--silver-light); }
    .card p { margin: 0; font-size: 13px; color: var(--text-muted); line-height: 1.5; }
    .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
    .grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }

    /* Click-to-Inspect Interactive Affordance */
    .inspectable {
      cursor: pointer;
      transition: border-color 0.16s, background-color 0.16s, transform 0.16s;
    }
    .inspectable:hover {
      border-color: var(--violet-border);
      background: rgba(24, 28, 40, 0.92);
    }
    .inspectable:focus-visible {
      outline: 2px solid var(--violet);
      outline-offset: 2px;
    }
    .insp-cue {
      font-size: 11px;
      color: var(--violet-text);
      opacity: 0.72;
      white-space: nowrap;
      transition: opacity 0.15s, transform 0.15s;
    }
    .inspectable:hover .insp-cue { opacity: 1; transform: translateX(2px); }

    /* Scroll Reveal (progressive enhancement; never stuck invisible) */
    .reveal {
      opacity: 1;
      transform: translate3d(0, 0, 0);
      transition: opacity 0.55s ease, transform 0.55s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .reveal.pre {
      opacity: 0.01;
      transform: translate3d(0, 18px, 0);
    }

    /* Overview Hero with Parallax Orbital Motif */
    .hero-banner {
      position: relative;
      overflow: hidden;
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 46px 38px;
      margin-bottom: 20px;
      background:
        radial-gradient(ellipse 65% 68% at 74% 12%, rgba(124, 58, 237, 0.16), transparent 72%),
        rgba(14, 16, 23, 0.86);
    }
    .hero-orbit {
      position: absolute;
      top: 50%;
      left: 50%;
      width: 960px;
      height: 440px;
      transform: translate(-50%, -46%) rotate(-14deg);
      pointer-events: none;
      opacity: 0.44;
      will-change: transform;
    }
    .hero-grid {
      position: relative;
      z-index: 1;
      display: grid;
      grid-template-columns: 1.22fr 0.78fr;
      gap: 38px;
      align-items: center;
    }
    .hero-copy-col, .hero-panel { will-change: transform; }
    .hero-banner h1 {
      font-size: 44px;
      font-weight: 600;
      letter-spacing: -0.032em;
      line-height: 1.07;
      margin: 0 0 14px;
      color: var(--silver-light);
    }
    .hero-banner h1 .muted-accent { color: var(--silver-dark); }
    .hero-banner p.hero-copy {
      font-size: 15px;
      color: var(--text-secondary);
      max-width: 560px;
      margin: 0 0 24px;
      line-height: 1.62;
    }
    .hero-panel {
      background: rgba(11, 13, 20, 0.86);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px;
    }
    .hero-panel-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding-bottom: 11px;
      margin-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }
    .hero-panel-title {
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--text-muted);
    }
    .pillar-list { display: flex; flex-direction: column; gap: 6px; }
    .pillar-item {
      display: grid;
      grid-template-columns: 24px 1fr auto;
      gap: 10px;
      align-items: start;
      padding: 9px 10px;
      border-radius: 9px;
      border: 1px solid transparent;
    }
    .pillar-num { font-size: 11px; font-weight: 600; color: var(--violet-text); padding-top: 2px; font-variant-numeric: tabular-nums; }
    .pillar-item strong { display: block; font-size: 13px; font-weight: 600; color: var(--text); margin-bottom: 1px; }
    .pillar-item span { font-size: 12px; color: var(--text-muted); line-height: 1.4; }

    /* KPIs */
    .kpi {
      background: rgba(14, 16, 23, 0.88);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .kpi-lbl { font-size: 10.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.09em; color: var(--text-muted); }
    .kpi-val { font-size: 27px; font-weight: 600; color: var(--silver-light); margin-top: 6px; letter-spacing: -0.02em; min-height: 32px; display: flex; align-items: flex-end; }
    .kpi-sub { font-size: 11.5px; color: var(--text-muted); margin-top: 4px; }

    /* Overview Tool Explorer Cards */
    .tool-card {
      background: rgba(14, 16, 23, 0.88);
      border: 1px solid var(--border);
      border-radius: 13px;
      padding: 18px 18px 16px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      min-height: 136px;
    }
    .tool-card-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .tool-card h4 { margin: 0; font-size: 14.5px; font-weight: 600; color: var(--silver-light); }
    .tool-card p { margin: 0; font-size: 12.5px; color: var(--text-muted); line-height: 1.48; flex: 1; }
    .tool-card-foot { display: flex; justify-content: space-between; align-items: center; padding-top: 6px; border-top: 1px solid rgba(226, 232, 240, 0.06); font-size: 11.5px; }

    /* How It Works Band */
    .flow-card {
      background: rgba(14, 16, 23, 0.86);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px;
      position: relative;
    }
    .flow-step-num { font-size: 11px; font-weight: 700; letter-spacing: 0.12em; color: var(--violet-text); margin-bottom: 8px; }
    .flow-card h4 { margin: 0 0 6px; font-size: 15.5px; font-weight: 600; color: var(--silver-light); }
    .flow-card p { margin: 0; font-size: 12.5px; color: var(--text-muted); line-height: 1.5; }

    /* Forms & Expandable Details */
    label.fl { display: block; font-size: 10.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.07em; color: var(--text-muted); margin: 10px 0 4px; }
    input, textarea, select {
      width: 100%;
      background: var(--bg-input);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 9px 11px;
      font-family: inherit;
      font-size: 13px;
    }
    input:focus, textarea:focus, select:focus { outline: none; border-color: var(--violet); box-shadow: 0 0 0 3px var(--violet-soft); }
    input[type="file"] { padding: 6px 8px; color: var(--text-muted); font-size: 12px; cursor: pointer; }
    input[type="file"]::file-selector-button {
      background: var(--bg-surface);
      color: var(--text);
      border: 1px solid var(--border-strong);
      border-radius: 7px;
      padding: 5px 11px;
      margin-right: 10px;
      font-family: inherit;
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      transition: border-color 0.15s, background-color 0.15s;
    }
    input[type="file"]::file-selector-button:hover { border-color: var(--violet-border); background: var(--bg-hover); }
    .opp-scores-grid > label:last-child:nth-child(odd) { grid-column: 1 / -1; }
    textarea { min-height: 78px; resize: vertical; }
    .row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; max-width: 100%; min-width: 0; }
    .row > div { min-width: 0; max-width: 100%; }
    .card, .kpi, .grid-2 > *, .grid-3 > *, .grid-4 > *, .split > * { min-width: 0; max-width: 100%; }
    .check-row { display: flex; gap: 14px; flex-wrap: wrap; margin-top: 8px; font-size: 12.5px; color: var(--text-secondary); }
    .check-row label { display: inline-flex; align-items: center; gap: 6px; cursor: pointer; }
    .check-row input[type=checkbox] { width: auto; }
    details.form-more {
      margin-top: 10px;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 8px 12px;
      background: rgba(10, 12, 18, 0.55);
    }
    details.form-more summary {
      cursor: pointer;
      font-size: 12px;
      font-weight: 500;
      color: var(--violet-text);
      padding: 2px 0;
    }

    /* 6-Column Module Rail & Stepper */
    .team-rail {
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 1px;
      background: var(--border);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
      margin-bottom: 14px;
    }
    .rail-item {
      border: none;
      background: var(--bg-elevated);
      padding: 13px 14px;
      text-align: left;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      gap: 4px;
      border-top: 2px solid transparent;
      transition: background-color 0.15s, border-color 0.15s;
    }
    .rail-item:hover { background: var(--bg-surface); }
    .rail-item.active { background: var(--bg-surface); border-top-color: var(--violet); }
    .rail-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
    .rail-num { font-size: 11px; font-weight: 600; color: var(--text-muted); font-variant-numeric: tabular-nums; }
    .rail-item.active .rail-num { color: var(--violet-text); }
    .rail-tag { font-size: 9.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-muted); }
    .rail-name { font-size: 13px; font-weight: 600; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

    .stepper {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 10px 16px;
      border: 1px solid var(--border);
      border-radius: 12px;
      background: rgba(14, 16, 23, 0.88);
      margin-bottom: 14px;
      overflow-x: auto;
    }
    .step-stage {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      flex-shrink: 0;
      font-size: 12px;
      font-weight: 500;
      color: var(--text-muted);
      cursor: pointer;
      padding: 4px 6px;
      border-radius: 8px;
      transition: background-color 0.15s, color 0.15s;
    }
    .step-stage:hover { background: rgba(255,255,255,0.05); color: var(--text); }
    .step-stage .s-dot {
      width: 21px;
      height: 21px;
      border-radius: 9999px;
      border: 1px solid var(--border-strong);
      background: var(--bg-input);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 10px;
      font-weight: 600;
    }
    .step-stage.done { color: var(--ok); }
    .step-stage.done .s-dot { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .step-stage.paused { color: var(--warn); }
    .step-stage.paused .s-dot { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .step-stage.active { color: var(--text); }
    .step-stage.active .s-dot { background: var(--violet-soft); border-color: var(--violet); color: var(--violet-text); }
    .step-line { flex: 1; min-width: 14px; height: 1px; background: var(--border); margin: 0 8px; }

    /* Side-by-Side Workbench (NO nested scroll traps!) */
    .workbench {
      display: grid;
      grid-template-columns: minmax(340px, 43%) minmax(0, 57%);
      border: 1px solid var(--border);
      border-radius: 16px;
      background: rgba(14, 16, 23, 0.90);
      min-height: 460px;
    }
    .wb-left {
      border-right: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .wb-right {
      background: rgba(11, 13, 19, 0.92);
      border-radius: 0 16px 16px 0;
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .composer-pane { padding: 20px 22px 16px; border-bottom: 1px solid var(--border); }
    .timeline-pane { flex: 1; display: flex; flex-direction: column; padding: 16px 22px 18px; }
    .output-head { padding: 14px 22px; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; gap: 10px; }
    .output-scroll { flex: 1; padding: 20px 22px; display: flex; flex-direction: column; gap: 12px; }
    .wb-footer {
      border-top: 1px solid var(--border);
      background: rgba(14, 16, 23, 0.92);
      border-radius: 0 0 16px 0;
      padding: 11px 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 10px;
    }

    .presets { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 12px; }
    .preset-chip {
      font-size: 11.5px;
      font-weight: 500;
      padding: 5px 10px;
      border-radius: 6px;
      background: var(--bg-surface);
      border: 1px solid var(--border);
      color: var(--text-secondary);
      cursor: pointer;
      transition: border-color 0.15s, color 0.15s;
    }
    .preset-chip:hover { border-color: var(--violet-border); color: var(--text); }

    /* Vertical Spine Timeline (natural flow, no wheel trap!) */
    .timeline { position: relative; display: flex; flex-direction: column; gap: 10px; padding-left: 18px; }
    .timeline::before { content: ''; position: absolute; left: 5px; top: 8px; bottom: 8px; width: 1px; background: var(--border-strong); }
    .timeline.empty { padding-left: 0; }
    .timeline.empty::before { display: none; }
    .timeline-empty {
      font-size: 12.5px;
      color: var(--text-muted);
      line-height: 1.55;
      padding: 18px 14px;
      border: 1px dashed var(--border);
      border-radius: 10px;
      text-align: center;
      background: var(--bg-input);
    }
    .step-item {
      position: relative;
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      animation: step-in 0.25s ease-out both;
    }
    .step-item::before {
      content: '';
      position: absolute;
      left: -17px;
      top: 14px;
      width: 9px;
      height: 9px;
      border-radius: 9999px;
      background: var(--silver-mid);
      border: 2px solid var(--bg-elevated);
    }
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
    .lc-pill {
      font-size: 11px;
      padding: 5px 10px;
      border-radius: 9999px;
      border: 1px solid var(--border);
      color: var(--text-muted);
      background: rgba(10, 12, 18, 0.8);
      cursor: pointer;
      transition: border-color 0.15s, color 0.15s;
    }
    .lc-pill:hover { border-color: var(--violet-border); color: var(--text); }
    .lc-pill.done { color: var(--ok); border-color: var(--ok-border); background: var(--ok-bg); }
    .lc-pill.paused { color: var(--warn); border-color: var(--warn-border); background: var(--warn-bg); }
    .lc-pill.warn { color: var(--warn); border-color: var(--warn-border); }
    .step-card {
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--violet);
      border-radius: 9px;
      padding: 10px 12px;
      margin-bottom: 8px;
    }
    .step-card.done { border-left-color: var(--ok); }
    .step-card.paused { border-left-color: var(--warn); background: var(--warn-bg); }
    .step-card.error { border-left-color: var(--err); background: var(--err-bg); }
    .step-head { display: flex; justify-content: space-between; font-size: 12.5px; font-weight: 600; color: var(--text); }
    .step-body { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-secondary); white-space: pre-wrap; margin-top: 4px; }

    /* HITL Approval Sheet */
    .approval-box { display: none; border: 1px solid var(--warn-border); background: var(--warn-bg); border-radius: 12px; padding: 14px 16px; margin-bottom: 10px; }
    .approval-box.visible { display: block; }
    .hitl-prompt { font-size: 13px; line-height: 1.55; color: #fefce8; white-space: pre-wrap; background: rgba(7,8,12,0.55); border: 1px solid var(--warn-border); border-radius: 8px; padding: 10px 12px; margin: 8px 0; max-height: 220px; overflow: auto; }

    /* Markdown Output Canvas (flows naturally, zero scroll lock) */
    .output-box {
      flex: 1;
      background: var(--bg-input);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px;
      min-height: 240px;
      font-size: 13.5px;
      line-height: 1.7;
      color: var(--text-secondary);
      word-break: break-word;
    }
    .output-box p { margin: 0 0 11px; }
    .output-box h1, .output-box h2, .output-box h3 { color: var(--silver-light); font-weight: 600; margin: 16px 0 8px; line-height: 1.25; }
    .output-box h1 { font-size: 21px; } .output-box h2 { font-size: 17px; } .output-box h3 { font-size: 14.5px; }
    .output-box ul, .output-box ol { margin: 6px 0 12px; padding-left: 22px; }
    .output-box li { margin: 3px 0; }
    .output-box code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; background: var(--bg-surface); border: 1px solid var(--border); border-radius: 5px; padding: 1px 5px; color: var(--silver-light); }
    .output-box pre { background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 12px; overflow-x: auto; font-size: 12px; }
    .output-box pre code { background: none; border: none; padding: 0; }
    .output-box a { color: var(--violet-text); text-decoration: underline; }
    .raw-pre { margin: 0; background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 14px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; line-height: 1.55; white-space: pre-wrap; color: var(--text-secondary); }

    /* Registry Index & Lists */
    .index-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
    .index-row {
      display: grid;
      grid-template-columns: 32px 1fr auto;
      align-items: center;
      gap: 12px;
      padding: 14px 16px;
      border: 1px solid var(--border);
      border-radius: 12px;
      background: rgba(14, 16, 23, 0.88);
    }
    .index-num { font-size: 12px; font-weight: 600; color: var(--violet-text); font-variant-numeric: tabular-nums; }
    .index-name { font-size: 14px; font-weight: 600; color: var(--silver-light); }
    .index-path { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-muted); margin-top: 2px; overflow-wrap: break-word; }

    .list-item {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      padding: 12px 14px;
      border: 1px solid var(--border);
      border-radius: 10px;
      background: rgba(19, 22, 32, 0.78);
      margin-bottom: 8px;
    }
    .list-item strong { font-size: 13px; color: var(--silver-light); display: block; }
    .list-item .meta { font-size: 11.5px; color: var(--text-muted); margin-top: 2px; line-height: 1.45; }
    .thread-chip {
      border: 1px solid var(--border);
      background: var(--bg-surface);
      color: var(--text-secondary);
      border-radius: 6px;
      padding: 4px 10px;
      font-size: 11.5px;
      font-weight: 500;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .thread-chip:hover { border-color: var(--violet-border); color: var(--text); }
    .thread-chip .t-dot { width: 6px; height: 6px; border-radius: 9999px; background: var(--ok); }
    .thread-chip .t-dot.interrupted { background: var(--warn); }
    .thread-chip .t-dot.error { background: var(--err); }
    .session-meta { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-muted); }

    .mem-col { background: rgba(19, 22, 32, 0.84); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
    .mem-col h4 { font-size: 14px; font-weight: 600; margin: 0 0 8px; color: var(--silver-light); }
    .mem-entry { font-size: 12.5px; line-height: 1.5; color: var(--text-secondary); padding: 8px 0; border-top: 1px solid var(--border); }
    .mem-entry:first-of-type { border-top: none; padding-top: 2px; }

    /* Right-Side Interactive Tool Inspector Drawer */
    .inspector-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.48);
      z-index: 58;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.2s ease;
    }
    body.inspector-open .inspector-backdrop {
      opacity: 1;
      pointer-events: auto;
    }
    @media (min-width: 1280px) {
      body.inspector-open .inspector-backdrop {
        display: none;
      }
    }
    .inspector-drawer {
      position: fixed;
      top: var(--topbar-h);
      right: 0;
      bottom: 0;
      width: min(var(--insp-w), 94vw);
      max-width: 100vw;
      overflow-x: hidden;
      z-index: 60;
      background: rgba(11, 13, 20, 0.96);
      backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px);
      border-left: 1px solid var(--border-strong);
      display: flex;
      flex-direction: column;
      transform: translate3d(100%, 0, 0);
      transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
      box-shadow: -16px 0 40px rgba(0, 0, 0, 0.45);
    }
    body.inspector-open .inspector-drawer {
      transform: translate3d(0, 0, 0);
    }
    .insp-head {
      padding: 16px 20px 14px;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
    }
    .insp-close {
      border: 1px solid var(--border-strong);
      background: var(--bg-surface);
      color: var(--text-secondary);
      border-radius: 8px;
      width: 30px;
      height: 30px;
      cursor: pointer;
      font-size: 16px;
      line-height: 1;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .insp-close:hover { color: var(--silver-light); border-color: var(--violet-border); }
    .insp-body {
      flex: 1;
      overflow-y: auto;
      overflow-x: hidden;
      padding: 18px 20px 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      min-width: 0;
    }
    .insp-title { font-size: 20px; font-weight: 600; color: var(--silver-light); margin: 2px 0 0; line-height: 1.25; overflow-wrap: break-word; }
    .insp-summary { font-size: 13.5px; color: var(--text-secondary); line-height: 1.6; margin: 0; overflow-wrap: break-word; word-break: break-word; }
    .insp-section h5 {
      font-size: 10.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--violet-text);
      margin: 0 0 8px;
    }
    .insp-steps {
      margin: 0;
      padding: 0;
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 7px;
    }
    .insp-steps li {
      display: grid;
      grid-template-columns: 22px minmax(0, 1fr);
      gap: 8px;
      font-size: 12.5px;
      color: var(--text-secondary);
      line-height: 1.48;
      background: rgba(19, 22, 32, 0.7);
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 8px 10px;
      min-width: 0;
      overflow-wrap: break-word;
      word-break: break-word;
    }
    .insp-steps li > span { min-width: 0; overflow-wrap: break-word; }
    .insp-steps .n {
      width: 20px;
      height: 20px;
      border-radius: 9999px;
      background: var(--violet-soft);
      border: 1px solid var(--violet-border);
      color: var(--violet-text);
      font-size: 10px;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      margin-top: 1px;
    }
    .insp-bullets { margin: 0; padding-left: 18px; font-size: 12.5px; color: var(--text-secondary); line-height: 1.55; overflow-wrap: break-word; }
    .insp-bullets li { margin: 3px 0; overflow-wrap: break-word; }
    .insp-foot {
      padding: 14px 20px;
      border-top: 1px solid var(--border);
      background: rgba(7, 8, 12, 0.65);
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }

    /* Toasts & Modals */
    .toast {
      position: fixed;
      bottom: 20px;
      left: 20px;
      z-index: 90;
      background: var(--bg-surface);
      border: 1px solid var(--violet-border);
      color: var(--text);
      padding: 10px 15px;
      border-radius: 10px;
      font-size: 12.5px;
      display: none;
      box-shadow: 0 12px 30px rgba(0,0,0,0.6);
    }
    .toast.show { display: block; }
    .modal-bg { position: fixed; inset: 0; background: rgba(0,0,0,0.72); z-index: 80; display: none; align-items: center; justify-content: center; padding: 20px; }
    .modal-bg.open { display: flex; }
    .modal { width: 100%; max-width: 440px; background: var(--bg-elevated); border: 1px solid var(--border-strong); border-radius: 16px; padding: 24px; }

    /* Strict Signed-Out Access Gate (merged from redesign) */
    body.auth-locked .app-shell,
    body.auth-locked #inspector-drawer,
    body.auth-locked #inspector-backdrop { display: none !important; }
    #access-gate {
      display: none;
      min-height: 100vh;
      width: 100%;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 28px 16px;
      position: relative;
      z-index: 2;
      background: transparent;
    }
    body.auth-locked #access-gate { display: flex; }
    .access-grid {
      width: 100%; max-width: 920px; display: grid;
      grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
      gap: 32px; align-items: center;
    }
    .access-brand { display: inline-flex; align-items: center; gap: 10px; margin-bottom: 14px; }
    .access-copy h1 { margin: 0 0 12px; font-size: clamp(28px, 4vw, 40px); line-height: 1.12; letter-spacing: -0.025em; font-weight: 600; color: var(--silver-light); }
    .access-copy p { margin: 0 0 14px; font-size: 15px; color: var(--text-secondary); line-height: 1.6; max-width: 440px; }
    .access-points { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 8px; }
    .access-points li { display: flex; align-items: flex-start; gap: 10px; font-size: 13.5px; color: var(--text-secondary); }
    .access-dot { width: 6px; height: 6px; border-radius: 999px; background: var(--violet); flex-shrink: 0; margin-top: 7px; }
    .access-card { background: rgba(14, 16, 23, 0.78); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px); border: 1px solid rgba(226, 232, 240, 0.15); border-radius: 14px; padding: 24px; box-shadow: 0 20px 56px rgba(0, 0, 0, 0.48); }
    .seg-tabs { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; padding: 4px; background: var(--bg-input); border: 1px solid var(--border); border-radius: 9px; margin-bottom: 18px; }
    .seg-tab { border: none; border-radius: 6px; padding: 8px 12px; font-family: inherit; font-size: 13.5px; font-weight: 500; color: var(--text-muted); background: transparent; cursor: pointer; }
    .seg-tab[aria-selected="true"] { background: var(--bg-surface); color: var(--silver-light); }
    .access-alert { border-radius: 8px; padding: 10px 12px; font-size: 13px; margin-bottom: 14px; border: 1px solid transparent; display: none; }
    .access-alert.show { display: block; }
    .access-alert.err { background: var(--err-bg); border-color: var(--err-border); color: var(--err); }
    .access-alert.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .access-alert.ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .access-footer { width: 100%; max-width: 920px; margin-top: 32px; padding-top: 16px; border-top: 1px solid var(--border); display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: center; justify-content: center; font-size: 12.5px; color: var(--text-muted); }
    .access-footer a, .public-link { color: var(--text-secondary); text-decoration: none; }
    .access-footer a:hover, .public-link:hover { color: var(--silver-light); text-decoration: underline; }
    .user-menu-wrap { position: relative; }
    .user-popover {
      position: absolute; top: calc(100% + 6px); right: 0; min-width: 220px;
      background: var(--bg-elevated); border: 1px solid var(--border-strong);
      border-radius: 12px; padding: 8px; z-index: 65; display: none;
      box-shadow: 0 16px 40px rgba(0, 0, 0, 0.55);
    }
    .user-popover.open { display: block; }
    .user-popover-head { padding: 6px 8px 8px; border-bottom: 1px solid var(--border); margin-bottom: 6px; }
    .user-popover-head strong { display: block; font-size: 13px; color: var(--silver-light); }
    .user-popover-head span { display: block; font-size: 11.5px; color: var(--text-muted); overflow-wrap: break-word; }
    @media (max-width: 780px) { .access-grid { grid-template-columns: 1fr; max-width: 440px; } }

    footer { border-top: 1px solid var(--border); padding: 28px 24px; background: rgba(14, 16, 23, 0.92); }
    .footer-inner { max-width: 1360px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--text-muted); }

    @media (min-width: 1101px) {
      .kb-sticky-col { position: sticky; top: calc(var(--topbar-h) + 18px); }
    }
    @media (max-width: 1279px) {
      body.inspector-open .content-col { padding-right: 0; }
    }
    @media (max-width: 1100px) {
      .hero-grid, .workbench, .split { grid-template-columns: 1fr; }
      .wb-left { border-right: none; border-bottom: 1px solid var(--border); }
      .wb-right, .wb-footer { border-radius: 0 0 16px 16px; }
      .team-rail { grid-template-columns: repeat(3, minmax(0, 1fr)); }
      .grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .grid-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 820px) {
      .opp-scores-grid { grid-template-columns: 1fr !important; }
      #view-validation .row { width: 100%; }
      #view-validation .card { overflow-x: hidden; }
      .page-title { font-size: 24px; }
      .btn.mobile-menu-btn, .mobile-menu-btn { display: inline-flex; }
      .sidebar-mobile-head { display: flex; }
      .app-sidebar {
        position: fixed;
        top: 0;
        left: 0;
        bottom: 0;
        height: 100vh;
        z-index: 75;
        background: #0e1017;
        transform: translateX(-100%);
        pointer-events: none;
        transition: transform 0.2s ease;
        box-shadow: 12px 0 36px rgba(0, 0, 0, 0.65);
        padding-top: 16px;
      }
      .app-sidebar.open, body.sidebar-open .app-sidebar { transform: translateX(0); pointer-events: auto; }
      .grid-2, .index-grid, .grid-4, .grid-3 { grid-template-columns: 1fr; }
      .hero-banner { padding: 28px 20px; }
      .hero-banner h1 { font-size: 28px; }
      .topbar-inner { padding: 10px 12px; gap: 8px; }
      main { padding: 18px 12px 44px; }
      .ws-select { width: 100%; }
      .inspector-drawer { width: min(360px, 100vw); }
    }
    @media (max-width: 560px) {
      .team-rail { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .ws-controls { width: 100%; justify-content: flex-start; }
      .user-popover { position: fixed; top: auto; left: 12px; right: 12px; bottom: auto; margin-top: 6px; min-width: 0; }
    }
    @media (prefers-reduced-motion: reduce) {
      .px-layer, .hero-orbit, .hero-copy-col, .hero-panel, [data-parallax] { transform: none !important; }
      .reveal, .reveal.pre { opacity: 1 !important; transform: none !important; transition: none !important; }
    }
__TUBES_CSS__
    /* Frosted Dark-Glass Surfaces over 3D Tubes Backdrop */
    .topbar { background: rgba(7, 8, 12, 0.74) !important; backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); }
    .app-sidebar { background: rgba(11, 13, 20, 0.76); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); }
    .card, .kpi, .tool-card, .flow-card, .hero-banner, .workbench, .modal, .inspector-drawer, .user-popover {
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
    }
    .card, .kpi, .tool-card, .flow-card { background: rgba(14, 16, 23, 0.74) !important; border-color: rgba(226, 232, 240, 0.14); }
    .hero-banner { background: linear-gradient(155deg, rgba(16, 18, 28, 0.76), rgba(9, 11, 17, 0.80)) !important; }
    .workbench { background: rgba(12, 14, 21, 0.76) !important; }
    .modal, .inspector-drawer, .user-popover { background: rgba(12, 14, 21, 0.88) !important; }
    footer { background: rgba(10, 12, 18, 0.78) !important; backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); }
    @media (max-width: 820px) {
      .app-sidebar { background: rgba(12, 14, 21, 0.94) !important; }
    }
  </style>
</head>
<body class="auth-locked">
__TUBES_HTML__
  <!-- Strict Signed-Out Access Gate -->
  <section id="access-gate" aria-label="Sign in to KRICHVORA">
    <div class="access-grid">
      <div class="access-copy">
        <div class="access-brand">
          <img src="/brand/krichvora-mark-dark.svg" alt="" width="30" height="30" />
          <span class="wordmark-text" style="font-size:16px;">KRICHVORA</span>
        </div>
        <h1>AI teams, knowledge, and approvals in one workspace.</h1>
        <p>Run missions, coordinate multi-agent workflows, search workspace documents, validate opportunities, and manage governance with human oversight.</p>
        <ul class="access-points">
          <li><span class="access-dot" aria-hidden="true"></span><span>Private workspace isolation with role-based permissions</span></li>
          <li><span class="access-dot" aria-hidden="true"></span><span>Human approval before sensitive actions go out</span></li>
          <li><span class="access-dot" aria-hidden="true"></span><span>Free-first AI providers and public data connectors</span></li>
        </ul>
      </div>
      <div class="access-card">
        <div class="seg-tabs" role="tablist" aria-label="Account access">
          <button type="button" class="seg-tab" id="gate-tab-login" role="tab" aria-selected="true" onclick="setGateMode('login')">Sign in</button>
          <button type="button" class="seg-tab" id="gate-tab-register" role="tab" aria-selected="false" onclick="setGateMode('register')">Register</button>
        </div>
        <h2 id="gate-title" style="margin:0 0 4px;font-size:18px;font-weight:600;">Welcome back</h2>
        <p id="gate-sub" style="margin:0 0 14px;font-size:13px;color:var(--text-muted);">Sign in to access your workspace.</p>
        <div id="gate-alert" class="access-alert" role="alert"></div>
        <form id="gate-form" onsubmit="submitGateAuth(event)" novalidate>
          <div id="gate-name-wrap" style="display:none;margin-bottom:10px;">
            <label class="fl" for="gate-name">Full name</label>
            <input id="gate-name" type="text" autocomplete="name" placeholder="Enter your name" />
          </div>
          <div style="margin-bottom:10px;">
            <label class="fl" for="gate-email">Email address</label>
            <input id="gate-email" type="email" autocomplete="email" placeholder="you@company.com" required />
          </div>
          <div style="margin-bottom:14px;">
            <label class="fl" for="gate-pw">Password</label>
            <input id="gate-pw" type="password" autocomplete="current-password" placeholder="Enter your password" minlength="6" required />
          </div>
          <button type="submit" class="btn btn-accent" id="gate-submit-btn" style="width:100%;padding:10px 14px;">Sign in</button>
        </form>
        <div id="gate-google-wrap" style="display:none;margin-top:14px;">
          <div style="display:flex;align-items:center;gap:10px;margin:0 0 12px;color:var(--text-muted);font-size:12px;">
            <span style="flex:1;height:1px;background:var(--border);"></span>
            <span>or</span>
            <span style="flex:1;height:1px;background:var(--border);"></span>
          </div>
          <a href="/api/auth/google/start" class="btn btn-outline" id="gate-google-btn" style="width:100%;padding:10px 14px;justify-content:center;gap:9px;text-decoration:none;">
            <svg width="17" height="17" viewBox="0 0 24 24" aria-hidden="true">
              <path fill="#EA4335" d="M12 10.2v3.9h5.5c-.2 1.3-1.5 3.9-5.5 3.9-3.3 0-6-2.7-6-6s2.7-6 6-6c1.9 0 3.1.8 3.9 1.5l2.6-2.5C16.8 3.4 14.6 2.5 12 2.5 6.8 2.5 2.5 6.8 2.5 12s4.3 9.5 9.5 9.5c5.5 0 9.1-3.9 9.1-9.3 0-.6-.1-1.1-.2-1.6H12z"/>
            </svg>
            <span>Continue with Google</span>
          </a>
        </div>
        <form id="gate-link-form" onsubmit="submitGoogleLinkConfirm(event)" style="display:none;" novalidate>
          <p id="gate-link-copy" style="margin:0 0 12px;font-size:13px;color:var(--text-secondary);line-height:1.5;"></p>
          <div style="margin-bottom:14px;">
            <label class="fl" for="gate-link-pw">Existing account password</label>
            <input id="gate-link-pw" type="password" autocomplete="current-password" placeholder="Enter your password to confirm link" required />
          </div>
          <div class="row" style="gap:8px;">
            <button type="submit" class="btn btn-accent" id="gate-link-submit" style="flex:1;padding:10px 14px;">Link &amp; sign in</button>
            <button type="button" class="btn btn-outline" onclick="cancelGoogleLink()">Cancel</button>
          </div>
        </form>
      </div>
    </div>
    <footer class="access-footer" aria-label="Public information">
      <span>KRICHVORA</span>
      <a href="/about">About &amp; FAQ</a>
      <a href="/privacy">Privacy Policy</a>
      <a href="/terms">Terms</a>
      <a href="/contact">Contact</a>
      <span class="tubes-hint" title="Move cursor to steer tubes, click open background to shift colors">
        <span class="tubes-swatches" data-tubes-swatches aria-hidden="true"></span>
        <span>Click space for colors</span>
      </span>
      <button type="button" class="btn btn-outline btn-sm" data-tubes-toggle aria-pressed="true" onclick="window.__krichvoraTubes && window.__krichvoraTubes.toggle()" style="padding:4px 9px;font-size:11.5px;">3D: On</button>
    </footer>
  </section>

  <div class="app-shell">
    <!-- Compact Top Bar -->
    <header class="topbar" id="topbar">
      <div class="topbar-inner">
        <div class="row" style="gap:10px;min-width:0;flex-wrap:nowrap;">
          <button type="button" class="btn btn-outline btn-sm mobile-menu-btn" id="sidebar-toggle-btn" aria-label="Toggle navigation" aria-expanded="false" onclick="toggleSidebar()">☰</button>
          <a href="#overview" class="brand-link" onclick="switchView('overview');return false;">
            <img src="/brand/krichvora-mark-dark.svg" alt="" width="26" height="26" />
            <span class="wordmark-text">KRICHVORA</span>
          </a>
        </div>
        <div class="ws-controls">
          <select id="ws-select" class="ws-select" onchange="onSwitchWorkspace()" aria-label="Active workspace"></select>
          <span class="badge" id="role-badge">owner</span>
          <button class="btn btn-outline btn-sm" data-tubes-toggle aria-pressed="true" onclick="window.__krichvoraTubes && window.__krichvoraTubes.toggle()" title="Toggle 3D background effect">3D: On</button>
          <button class="btn btn-outline btn-sm" id="insp-toggle-btn" aria-label="Help and tool guide" onclick="toggleInspector()">? Guide</button>
          <button class="btn btn-outline btn-sm" onclick="openWsModal()">+ Workspace</button>
          <div class="user-menu-wrap">
            <button class="btn btn-outline btn-sm" id="auth-btn" aria-haspopup="dialog" aria-expanded="false" onclick="toggleUserMenu()">Account ▾</button>
            <div class="user-popover" id="user-popover" role="dialog" aria-label="Account menu">
              <div class="user-popover-head">
                <strong id="user-pop-name">Account</strong>
                <span id="user-pop-email"></span>
                <div style="margin-top:6px;"><span class="badge violet" id="user-pop-role">member</span></div>
              </div>
              <button class="btn btn-danger btn-sm" style="width:100%;" onclick="signOut()">Sign out</button>
            </div>
          </div>
        </div>
      </div>
    </header>

    <div class="shell-body">
      <div class="sidebar-backdrop" id="sidebar-backdrop" onclick="closeSidebar()"></div>
      <nav class="app-sidebar" id="app-sidebar" aria-label="Platform navigation">
        <div class="sidebar-mobile-head">
          <span class="wordmark-text" style="font-size:12.5px;">Menu</span>
          <button type="button" class="btn btn-outline btn-sm" id="sidebar-close-btn" aria-label="Close navigation" onclick="closeSidebar()">×</button>
        </div>
        <button class="vtab active" data-view="overview" onclick="switchView('overview')">Overview</button>
        <button class="vtab" data-view="missions" onclick="switchView('missions')">Mission Engine</button>
        <button class="vtab" data-view="studio" onclick="switchView('studio')">Workforce Studio</button>
        <button class="vtab" data-view="agents" onclick="switchView('agents')">Agents &amp; Registry</button>
        <button class="vtab" data-view="knowledge" onclick="switchView('knowledge')">Knowledge &amp; Search</button>
        <button class="vtab" data-view="memory" onclick="switchView('memory')">Memory</button>
        <button class="vtab" data-view="validation" onclick="switchView('validation')">Validation (P3)</button>
        <button class="vtab" data-view="control" onclick="switchView('control')">Control Center</button>
        <button class="vtab" data-view="brand" onclick="switchView('brand')">Brand System</button>
      </nav>
      <div class="content-col">
        <main>
      <!-- 1. OVERVIEW -->
      <section class="view active" id="view-overview">
        <div class="hero-banner">
          <svg class="hero-orbit" data-parallax="-0.22" data-parallax-rot="0.02" viewBox="0 0 960 440" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
            <ellipse cx="480" cy="220" rx="445" ry="142" stroke="rgba(203,213,225,0.16)" stroke-width="1"/>
            <ellipse cx="480" cy="220" rx="342" ry="108" stroke="#8b5cf6" stroke-opacity="0.52" stroke-width="1.5"/>
            <ellipse cx="480" cy="220" rx="228" ry="70" stroke="rgba(167,139,250,0.32)" stroke-width="1"/>
          </svg>
          <div class="hero-grid">
            <div class="hero-copy-col" data-parallax="0.08">
              <div class="eyebrow">AI Workforce Platform</div>
              <h1>Turn complex work into <span class="muted-accent">coordinated intelligent execution.</span></h1>
              <p class="hero-copy">
                Describe what you need done. KRICHVORA plans the steps, runs the right agents using your workspace knowledge, verifies the output, and pauses for your approval before anything important is sent.
              </p>
              <div class="row" style="margin-bottom:18px;">
                <button class="btn btn-primary btn-lg" onclick="switchView('missions')">Launch Mission Engine</button>
                <button class="btn btn-outline btn-lg" onclick="switchView('studio')">Open Workforce Studio</button>
                <button class="btn btn-outline btn-lg" onclick="inspectKey('platform_overview')">How It Works</button>
              </div>
              <div class="row" id="ov-runtime-badges">
                <span class="badge"><span class="dot pulse"></span> Checking active runtime…</span>
              </div>
            </div>

            <aside class="hero-panel" data-parallax="-0.06" aria-label="Operating principles">
              <div class="hero-panel-head">
                <span class="hero-panel-title">Operating Principles</span>
                <span class="badge violet">Click any item</span>
              </div>
              <div class="pillar-list">
                <div class="pillar-item inspectable" tabindex="0" onclick="inspectKey('pillar_coord')">
                  <span class="pillar-num">01</span>
                  <div><strong>Coordinated Execution</strong><span>Specialized agents work together step by step.</span></div>
                  <span class="insp-cue">→</span>
                </div>
                <div class="pillar-item inspectable" tabindex="0" onclick="inspectKey('pillar_verify')">
                  <span class="pillar-num">02</span>
                  <div><strong>Verified Outputs</strong><span>Answers are checked against sources before delivery.</span></div>
                  <span class="insp-cue">→</span>
                </div>
                <div class="pillar-item inspectable" tabindex="0" onclick="inspectKey('pillar_hitl')">
                  <span class="pillar-num">03</span>
                  <div><strong>Human Oversight</strong><span>Important actions pause so you can approve or edit.</span></div>
                  <span class="insp-cue">→</span>
                </div>
                <div class="pillar-item inspectable" tabindex="0" onclick="inspectKey('pillar_iso')">
                  <span class="pillar-num">04</span>
                  <div><strong>Private &amp; Tracked</strong><span>Each workspace keeps its own data, permissions, and log.</span></div>
                  <span class="insp-cue">→</span>
                </div>
              </div>
            </aside>
          </div>
        </div>

        <!-- Live KPIs -->
        <div class="grid-4 reveal" style="margin-bottom:18px;">
          <div class="kpi inspectable" tabindex="0" onclick="inspectKey('kpi_missions')">
            <div class="kpi-lbl">Missions Completed</div>
            <div class="kpi-val" id="ov-completed">0</div>
            <div class="kpi-sub" id="ov-awaiting">0 awaiting approval</div>
          </div>
          <div class="kpi inspectable" tabindex="0" onclick="inspectKey('kpi_docs')">
            <div class="kpi-lbl">Knowledge Docs</div>
            <div class="kpi-val" id="ov-docs">0</div>
            <div class="kpi-sub">Private to this workspace</div>
          </div>
          <div class="kpi inspectable" tabindex="0" onclick="inspectKey('kpi_agents')">
            <div class="kpi-lbl">Agents &amp; Graphs</div>
            <div class="kpi-val" id="ov-agents">10</div>
            <div class="kpi-sub" id="ov-ints">0 integrations active</div>
          </div>
          <div class="kpi inspectable" tabindex="0" onclick="inspectKey('kpi_eval')">
            <div class="kpi-lbl">Evaluation Score</div>
            <div class="kpi-val" id="ov-eval">—</div>
            <div class="kpi-sub" id="ov-model">Loading model…</div>
          </div>
        </div>

        <!-- Quick Launch + Capabilities -->
        <div class="grid-2 reveal" style="margin-bottom:32px;">
          <div class="card">
            <h3>Quick Mission Launch</h3>
            <p style="margin-bottom:10px;">Type a simple goal to run it right away inside the active workspace.</p>
            <input id="quick-mission-input" placeholder="e.g., Summarize our Operating Handbook approval policy with citations" />
            <div class="row" style="margin-top:10px;">
              <button class="btn btn-accent btn-sm" onclick="launchQuickMission()">Start Mission</button>
              <button class="btn btn-outline btn-sm" onclick="switchView('knowledge')">Browse Knowledge</button>
            </div>
          </div>
          <div class="card">
            <div class="row" style="justify-content:space-between;margin-bottom:6px;">
              <h3 style="margin:0;">Platform Capabilities</h3>
              <span class="section-hint">Click any tag for details</span>
            </div>
            <div class="row" style="margin-top:10px;">
              <span class="badge ok inspectable" onclick="inspectKey('cap_workspaces')">Workspaces</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_missions')">9-Stage Missions</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_studio')">6 Live Teams</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_agents')">Custom Agents</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_kb')">Isolated RAG</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_search')">Free Web Search</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_live')">Live Public Data</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_memory')">Memory</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_control')">RBAC &amp; Audit</span>
              <span class="badge ok inspectable" onclick="inspectKey('tool_validation')">Validation (P3)</span>
            </div>
          </div>
        </div>

        <!-- Scrollable Section: How It Works (3 Simple Steps) -->
        <div class="section-block reveal" data-parallax="0.03">
          <div class="section-head">
            <div>
              <div class="eyebrow">Simple 3-Step Flow</div>
              <h3>How KRICHVORA works</h3>
            </div>
            <span class="section-hint">Click any step to read how it operates</span>
          </div>
          <div class="grid-3">
            <div class="flow-card inspectable" tabindex="0" onclick="inspectKey('flow_1')">
              <div class="flow-step-num">STEP 01</div>
              <h4>Describe the outcome</h4>
              <p>Enter a plain-English task in Mission Engine or pick a ready-made team in Workforce Studio.</p>
              <div style="margin-top:10px;"><span class="insp-cue">See details →</span></div>
            </div>
            <div class="flow-card inspectable" tabindex="0" onclick="inspectKey('flow_2')">
              <div class="flow-step-num">STEP 02</div>
              <h4>Agents work &amp; verify</h4>
              <p>Specialists pull approved workspace docs or free live sources, draft the deliverable, and check grounding.</p>
              <div style="margin-top:10px;"><span class="insp-cue">See details →</span></div>
            </div>
            <div class="flow-card inspectable" tabindex="0" onclick="inspectKey('flow_3')">
              <div class="flow-step-num">STEP 03</div>
              <h4>Review, approve &amp; export</h4>
              <p>Pause sensitive steps for human sign-off, then export clean results with a full activity record.</p>
              <div style="margin-top:10px;"><span class="insp-cue">See details →</span></div>
            </div>
          </div>
        </div>

        <!-- Scrollable Section: Interactive Tool Explorer -->
        <div class="section-block reveal" style="margin-top:38px;">
          <div class="section-head">
            <div>
              <div class="eyebrow">Platform Directory</div>
              <h3>Explore every tool</h3>
            </div>
            <span class="section-hint">Click any card to see how it works on the right side</span>
          </div>
          <div class="grid-3" id="overview-tools-grid"></div>
        </div>
      </section>

      <!-- 2. MISSION ENGINE -->
      <section class="view" id="view-missions">
        <div class="row" style="justify-content:space-between;align-items:flex-end;margin-bottom:14px;">
          <div>
            <div class="eyebrow">9-Stage Execution</div>
            <h2 class="page-title" style="margin:0;">Mission Engine</h2>
            <p class="page-sub" style="margin:4px 0 0;">Turn one plain-English objective into a planned, verified, exportable deliverable. Click any stage pill to see what happens.</p>
          </div>
          <button class="btn btn-outline btn-sm" onclick="inspectKey('tool_missions')">How Mission Engine Works</button>
        </div>

        <div class="lifecycle" id="mission-lifecycle">
          <span class="lc-pill" onclick="inspectStage(1)">1 Input</span>
          <span class="lc-pill" onclick="inspectStage(2)">2 Intent</span>
          <span class="lc-pill" onclick="inspectStage(3)">3 Plan</span>
          <span class="lc-pill" onclick="inspectStage(4)">4 Agent &amp; Model</span>
          <span class="lc-pill" onclick="inspectStage(5)">5 Execute</span>
          <span class="lc-pill" onclick="inspectStage(6)">6 Verify</span>
          <span class="lc-pill" onclick="inspectStage(7)">7 Approve</span>
          <span class="lc-pill" onclick="inspectStage(8)">8 Deliver</span>
          <span class="lc-pill" onclick="inspectStage(9)">9 Record</span>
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
            <div id="msn-steps" style="margin-top:10px;"><p>Submit a mission to see every stage run step by step.</p></div>
          </div>

          <div>
            <div class="card" style="margin-bottom:16px;">
              <div class="row" style="justify-content:space-between;margin-bottom:10px;">
                <h3 style="margin:0;">Deliverable &amp; Verification</h3>
                <div class="row" id="msn-exports" style="display:none;">
                  <button class="btn btn-outline btn-sm" id="exp-md" onclick="exportMission('md')">Export .md</button>
                  <button class="btn btn-outline btn-sm" id="exp-txt" onclick="exportMission('txt')">Export .txt</button>
                  <button class="btn btn-outline btn-sm" id="exp-json" onclick="exportMission('json')">Export .json</button>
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

      <!-- 3. WORKFORCE STUDIO -->
      <section class="view" id="view-studio">
        <div class="row" style="justify-content:space-between;align-items:flex-end;margin-bottom:14px;">
          <div>
            <div class="eyebrow">Live Multi-Agent Teams</div>
            <h2 class="page-title" style="margin:0;">Workforce Studio</h2>
            <p class="page-sub" style="margin:4px 0 0;">Pick a team to watch handoffs, tool calls, memory updates, and human approvals live. Click any team or stage to explain it on the right.</p>
          </div>
          <button class="btn btn-outline btn-sm" onclick="inspectWorkflow(ACTIVE_WF)">Explain Active Team</button>
        </div>

        <div class="team-rail" id="team-rail"></div>
        <div class="stepper" id="stepper"></div>

        <div class="workbench">
          <div class="wb-left">
            <div class="composer-pane">
              <div class="row" style="justify-content:space-between;margin-bottom:6px;">
                <h3 id="wf-title" style="margin:0;font-size:19px;">Customer Operations</h3>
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
                <div class="timeline-empty">Routing decisions, handoffs, tool calls, and memory updates appear here as the team runs.</div>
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
              <div class="output-box" id="wf-output">Ready to execute. Pick a team and click Run Workflow.</div>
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
        <div class="eyebrow">Agents &amp; Graphs</div>
        <h2 class="page-title">Agents &amp; Registry</h2>
        <p class="page-sub">Create custom workspace agents or browse the ready-made library and all 10 execution graphs. Click any item to inspect what it does.</p>

        <div class="split">
          <div class="card">
            <h3>Custom Agent Builder</h3>
            <label class="fl">Agent Name</label><input id="ag-name" placeholder="e.g., Client Proposal Reviewer" />
            <label class="fl">Purpose</label><input id="ag-purpose" placeholder="What outcome does this agent deliver?" />
            <label class="fl">Instructions &amp; Expected Output</label>
            <textarea id="ag-instr" placeholder="Tone, steps, formatting rules, and limits..."></textarea>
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
              <label><input type="checkbox" id="ag-appr" /> Require Approval</label>
            </div>
            <div class="row" style="margin-top:14px;">
              <button class="btn btn-accent btn-sm" onclick="saveCustomAgent()">Create Agent</button>
              <button class="btn btn-outline btn-sm" onclick="inspectKey('tool_agents')">How Builder Works</button>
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

        <div class="section-block">
          <div class="section-head">
            <div>
              <div class="eyebrow">Workflow Directory</div>
              <h3>Ten Registered Execution Graphs</h3>
            </div>
            <span class="section-hint">Click any graph row for details</span>
          </div>
          <div class="index-grid" id="graph-list"></div>
        </div>
      </section>

      <!-- 5. KNOWLEDGE BASE + SEARCH + FREE DATASETS + LIVE FEEDS -->
      <section class="view" id="view-knowledge">
        <div class="eyebrow">Workspace Context &amp; Free Data</div>
        <h2 class="page-title">Knowledge &amp; Search</h2>
        <p class="page-sub">Add private docs for this workspace or pull from free public search, academic papers, and live data feeds. Click any tool card or item to inspect it.</p>

        <div class="split">
          <div class="card kb-sticky-col">
            <h3>Add Workspace Document</h3>
            <label class="fl">Title</label><input id="kb-title" placeholder="e.g., Q4 Client Onboarding Policy" />
            <label class="fl">Source Type</label>
            <select id="kb-type">
              <option value="markdown">Markdown</option>
              <option value="text">Plain Text</option>
              <option value="policy">Internal Policy</option>
              <option value="notes">Meeting Notes</option>
            </select>
            <label class="fl">Upload (.txt / .md / .csv / .json) or paste</label>
            <input type="file" id="kb-file" accept=".txt,.md,.csv,.json" onchange="readKbFile(event)" style="margin-bottom:8px;" />
            <textarea id="kb-content" style="min-height:116px;" placeholder="Paste SOPs, product notes, or policy text..."></textarea>
            <div class="row" style="margin-top:12px;">
              <button class="btn btn-accent btn-sm" onclick="ingestDoc()">Index Document</button>
              <button class="btn btn-outline btn-sm" onclick="inspectKey('tool_kb')">How RAG Works</button>
            </div>
            <div style="margin-top:16px;padding-top:14px;border-top:1px solid var(--border);">
              <div class="eyebrow">One-Click Starter Packs</div>
              <div class="row" style="margin-top:8px;">
                <button class="btn btn-outline btn-sm" onclick="loadStarterPack('sops')">Business SOPs</button>
                <button class="btn btn-outline btn-sm" onclick="loadStarterPack('product_docs')">KRICHVORA Docs</button>
                <button class="btn btn-outline btn-sm" onclick="loadStarterPack('free_datasets')">Free Datasets (8)</button>
                <button class="btn btn-primary btn-sm" onclick="loadStarterPack('all')">Load All Packs</button>
              </div>
            </div>
          </div>

          <div>
            <div class="card" style="margin-bottom:16px;">
              <h3>Search Active Workspace</h3>
              <div class="row" style="margin-top:8px;">
                <input id="kb-query" placeholder="Search docs in this workspace..." style="flex:1;" />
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

        <div class="card section-block">
          <div class="row" style="justify-content:space-between;margin-bottom:6px;">
            <div>
              <div class="eyebrow" style="margin-bottom:2px;">Zero-Key Retrieval</div>
              <h3 style="margin:0;">Web Search</h3>
            </div>
            <button class="btn btn-outline btn-sm" onclick="inspectKey('tool_search')">How Web Search Works</button>
          </div>
          <p style="margin-bottom:10px;">DuckDuckGo, Instant Answer, docs fallback, and Wikipedia (auto-upgrades if Tavily is configured).</p>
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

        <div class="card section-block">
          <div class="row" style="justify-content:space-between;margin-bottom:6px;">
            <div>
              <div class="eyebrow" style="margin-bottom:2px;">Open-Access Research</div>
              <h3 style="margin:0;">arXiv &amp; OpenAlex Papers</h3>
            </div>
            <button class="btn btn-outline btn-sm" onclick="inspectKey('tool_papers')">How It Works</button>
          </div>
          <p style="margin-bottom:10px;">Search free research papers and save any result into your workspace Knowledge Base.</p>
          <div class="row" style="margin-bottom:10px;">
            <input id="paper-q" value="multi-agent LLM orchestration" placeholder="Search topic..." style="flex:1;" />
            <select id="paper-src" style="width:140px;">
              <option value="all">All Sources</option>
              <option value="arxiv">arXiv</option>
              <option value="openalex">OpenAlex</option>
            </select>
            <button class="btn btn-accent btn-sm" onclick="searchPapers()">Search Papers</button>
          </div>
          <div id="paper-results"></div>
        </div>

        <div class="card section-block">
          <div class="row" style="justify-content:space-between;margin-bottom:6px;">
            <div>
              <div class="eyebrow" style="margin-bottom:2px;">Live Public Feeds</div>
              <h3 style="margin:0;">Europe PMC, Hacker News, RSS, World Bank &amp; SEC EDGAR</h3>
            </div>
            <button class="btn btn-outline btn-sm" onclick="inspectKey('tool_live')">How Live Data Works</button>
          </div>
          <p style="margin-bottom:10px;">Pull real-time public data with zero API key and save items straight to your Knowledge Base.</p>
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
            <button class="preset-chip" onclick="quickLive('rss','langchain')">RSS: LangChain</button>
            <button class="preset-chip" onclick="quickLive('worldbank','IND NY.GDP.MKTP.CD')">World Bank: India GDP</button>
            <button class="preset-chip" onclick="quickLive('sec','MSFT')">SEC: MSFT</button>
          </div>
          <div id="live-results"></div>
        </div>
      </section>

      <!-- 6. PERSISTENT MEMORY -->
      <section class="view" id="view-memory">
        <div class="row" style="justify-content:space-between;align-items:flex-end;margin-bottom:14px;">
          <div>
            <div class="eyebrow">Cross-Session Context</div>
            <h2 class="page-title" style="margin:0;">Persistent Memory</h2>
            <p class="page-sub" style="margin:4px 0 0;">Click any memory column to see how agents remember preferences and notes across runs.</p>
          </div>
          <div class="row">
            <button class="btn btn-outline btn-sm" onclick="loadMemory()">Refresh</button>
            <button class="btn btn-outline btn-sm" onclick="toggleMemRaw()">JSON</button>
          </div>
        </div>
        <div class="grid-3" id="mem-cards"></div>
        <pre class="raw-pre" id="mem-raw" style="display:none;margin-top:16px;"></pre>
      </section>

      <!-- 7. PHASE 3 MARKET VALIDATION -->
      <section class="view" id="view-validation">
        <div class="row" style="justify-content:space-between;align-items:flex-end;margin-bottom:14px;">
          <div>
            <div class="eyebrow">Phase 3 · Customer Discovery</div>
            <h2 class="page-title" style="margin:0;">Market Validation Workbench</h2>
            <p class="page-sub" style="margin:4px 0 0;">Log real customer interviews, test H1–H5 hypotheses, score 3 opportunities, and design pilots. Nothing is fabricated or pre-filled.</p>
          </div>
          <div class="row">
            <span class="badge warn" id="p3-rec-badge">PENDING</span>
            <button class="btn btn-outline btn-sm" onclick="inspectKey('tool_validation')">Guide</button>
            <button class="btn btn-outline btn-sm" id="p3-exp-md" onclick="p3ExportReport('md')">Report .md</button>
            <button class="btn btn-outline btn-sm" id="p3-exp-json" onclick="p3ExportReport('json')">Export .json</button>
          </div>
        </div>

        <div class="grid-4" style="margin-bottom:16px;">
          <div class="kpi inspectable" onclick="inspectKey('tool_validation')"><div class="kpi-lbl">Interviews Completed</div><div class="kpi-val" id="p3-iv-cnt">0 / 20</div><div class="kpi-sub">4 segments × 5 target</div></div>
          <div class="kpi inspectable" onclick="inspectKey('p3_recurring')"><div class="kpi-lbl">Recurring Problems</div><div class="kpi-val" id="p3-rec-cnt">0 / 12</div><div class="kpi-sub" id="p3-rec-den">0 of 0 completed</div></div>
          <div class="kpi inspectable" onclick="inspectKey('p3_proto')"><div class="kpi-lbl">Prototype Reviews</div><div class="kpi-val" id="p3-proto-cnt">0 / 8</div><div class="kpi-sub">Willing to test prototype</div></div>
          <div class="kpi inspectable" onclick="inspectKey('p3_pilot')"><div class="kpi-lbl">Pilot Commitments</div><div class="kpi-val" id="p3-pilot-cnt">0 / 3</div><div class="kpi-sub" id="p3-lead-uc">Use case: Pending evidence</div></div>
        </div>

        <div class="card" style="margin-bottom:16px;">
          <div class="row" style="justify-content:space-between;margin-bottom:10px;">
            <h3 style="margin:0;">Segment Coverage</h3>
            <span class="session-meta" id="p3-rec-reason"></span>
          </div>
          <div class="grid-4" id="p3-segments"></div>
        </div>

        <div class="split" style="margin-bottom:16px;">
          <div class="card">
            <h3>Log Customer Interview</h3>
            <div class="grid-2">
              <div><label class="fl">Segment</label><select id="p3-seg"><option value="founders">Founders / Business Owners</option><option value="operations">Operations / Team Managers</option><option value="consultants">Consultants / Independents</option><option value="tech_leaders">Tech / AI Decision-Makers</option></select></div>
              <div><label class="fl">Date</label><input id="p3-date" type="date" /></div>
            </div>
            <div class="grid-2">
              <div><label class="fl">Participant Role</label><input id="p3-role" placeholder="e.g., Head of Operations" /></div>
              <div><label class="fl">Organization Type</label><input id="p3-org" placeholder="e.g., 15-person agency" /></div>
            </div>
            <label class="fl">Problem (participant's words)</label><textarea id="p3-prob" style="min-height:60px;" placeholder="Direct quote or exact description..."></textarea>
            <div class="grid-2">
              <div><label class="fl">Willingness to Test</label><input id="p3-wtt" placeholder="Prototype review commitment" /></div>
              <div><label class="fl">Willingness to Pay</label><input id="p3-wtp" placeholder="Budget / paid pilot signal" /></div>
            </div>

            <details class="form-more">
              <summary>More 18-field register notes (examples, tools, objections, security)</summary>
              <div class="grid-2">
                <div><label class="fl">Recent Example</label><input id="p3-ex" placeholder="Last real occurrence" /></div>
                <div><label class="fl">Frequency</label><input id="p3-freq" placeholder="e.g., 3x/week" /></div>
              </div>
              <div class="grid-2">
                <div><label class="fl">Current Tools &amp; Workarounds</label><input id="p3-tools" placeholder="Slack, Sheets, ChatGPT..." /></div>
                <div><label class="fl">Time / Cost / Impact</label><input id="p3-impact" placeholder="e.g., 6 hrs/week" /></div>
              </div>
              <div class="grid-2">
                <div><label class="fl">Current Failure Points</label><input id="p3-fail" placeholder="Where it breaks or stalls" /></div>
                <div><label class="fl">Required Integrations</label><input id="p3-int" placeholder="Gmail, Notion, HubSpot..." /></div>
              </div>
              <div class="grid-2">
                <div><label class="fl">Security / Privacy Needs</label><input id="p3-sec" placeholder="SSO, data isolation, review..." /></div>
                <div><label class="fl">Reaction to Neutral Concept</label><input id="p3-react" placeholder="What resonated or felt unclear" /></div>
              </div>
              <div class="grid-2">
                <div><label class="fl">Main Objections</label><input id="p3-obj" placeholder="Trust, cost, switching..." /></div>
                <div><label class="fl">Agreed Next Step</label><input id="p3-next" placeholder="e.g., Review Jan 5" /></div>
              </div>
              <label class="fl">Researcher Interpretation</label><input id="p3-interp" placeholder="Separate from direct observations" />
            </details>

            <div class="check-row">
              <label><input type="checkbox" id="p3-consent" /> Consent obtained (required)</label>
              <label><input type="checkbox" id="p3-f-rec" /> Recurring problem</label>
              <label><input type="checkbox" id="p3-f-proto" /> Prototype interest</label>
              <label><input type="checkbox" id="p3-f-pilot" /> Pilot commitment</label>
            </div>
            <div class="row" style="margin-top:12px;">
              <button class="btn btn-accent btn-sm" onclick="p3SaveInterview()">Save Interview Record</button>
            </div>
          </div>

          <div>
            <div class="card" style="margin-bottom:16px;">
              <h3>Logged Interviews</h3>
              <div id="p3-interviews-list" style="margin-top:8px;"></div>
            </div>
            <div class="card" style="margin-bottom:16px;">
              <h3>Interview Guide &amp; Neutral Script</h3>
              <details style="margin-top:8px;">
                <summary style="cursor:pointer;color:var(--violet-text);font-size:12.5px;font-weight:500;">Show opening script, 15 questions &amp; concept test</summary>
                <div id="p3-guide-body" style="margin-top:10px;font-size:12.5px;color:var(--text-secondary);line-height:1.6;"></div>
              </details>
            </div>
            <div class="card">
              <h3>Phase 3 Completion Checklist</h3>
              <div id="p3-checklist" style="margin-top:10px;"></div>
            </div>
          </div>
        </div>

        <div class="grid-2" style="margin-bottom:16px;">
          <div class="card">
            <h3>Validation Hypotheses (H1–H5)</h3>
            <p style="margin-bottom:10px;">Link real interview IDs before marking anything supported.</p>
            <div id="p3-hypotheses"></div>
          </div>
          <div class="card">
            <h3>Weighted Opportunity Matrix (1–5)</h3>
            <p style="margin-bottom:10px;">Score each entry point using interview evidence. Click a row to inspect.</p>
            <div id="p3-opportunities"></div>
          </div>
        </div>

        <div class="card">
          <h3>Pilot Design Template (14 Fields)</h3>
          <div class="grid-2">
            <div><label class="fl">Organization / Participant</label><input id="pl-org" placeholder="Acme Agency" /></div>
            <div><label class="fl">Segment &amp; Role</label><input id="pl-role" placeholder="Operations Manager" /></div>
          </div>
          <label class="fl">Problem Being Addressed</label><input id="pl-prob" placeholder="Weekly client reporting bottleneck" />
          <div class="grid-2">
            <div><label class="fl">Success Metric &amp; Target</label><input id="pl-metric" placeholder="Cut prep time 40%" /></div>
            <div><label class="fl">Paid / Unpaid Status</label><select id="pl-paid"><option value="discussion">In Discussion</option><option value="unpaid_pilot">Unpaid Pilot</option><option value="paid_pilot">Paid Pilot</option></select></div>
          </div>
          <details class="form-more">
            <summary>More pilot design fields (workflow, baseline, access, consent)</summary>
            <div class="grid-2">
              <div><label class="fl">Existing Workflow &amp; Tools</label><input id="pl-exist" placeholder="Docs, Slack, Sheets..." /></div>
              <div><label class="fl">Proposed KRICHVORA Workflow</label><input id="pl-prop" placeholder="Research -> cite -> review" /></div>
            </div>
            <div class="grid-2">
              <div><label class="fl">Baseline Time / Cost / Error</label><input id="pl-base" placeholder="8 hrs/week manual" /></div>
              <div><label class="fl">Required Integrations</label><input id="pl-int" placeholder="KB, web search, export" /></div>
            </div>
            <div class="grid-2">
              <div><label class="fl">Pilot Duration</label><input id="pl-dur" placeholder="e.g., 2 weeks" /></div>
              <div><label class="fl">Human Approval Points</label><input id="pl-appr" placeholder="Manager approves before send" /></div>
            </div>
            <div class="grid-2">
              <div><label class="fl">Data Handling &amp; Consent</label><input id="pl-consent" placeholder="Test data only / DPA" /></div>
              <div><label class="fl">Owner &amp; Decision-Maker</label><input id="pl-owner" placeholder="VP Ops" /></div>
            </div>
            <label class="fl">Next Agreed Action &amp; Date</label><input id="pl-next" placeholder="Kickoff 2027-01-10" />
          </details>
          <div class="row" style="margin-top:10px;">
            <button class="btn btn-accent btn-sm" onclick="p3SavePilot()">Add Pilot Record</button>
          </div>
          <div id="p3-pilots-list" style="margin-top:12px;"></div>
        </div>
      </section>

      <!-- 8. CONTROL CENTER -->
      <section class="view" id="view-control">
        <div class="row" style="justify-content:space-between;align-items:flex-end;margin-bottom:14px;">
          <div>
            <div class="eyebrow">Governance &amp; Visibility</div>
            <h2 class="page-title" style="margin:0;">Control Center</h2>
            <p class="page-sub" style="margin:4px 0 0;">Control which tools agents can call, team roles, model preferences, evaluations, and audit history. Click any item to explain it.</p>
          </div>
          <button class="btn btn-outline btn-sm" onclick="inspectKey('tool_control')">How Governance Works</button>
        </div>

        <div class="grid-4" style="margin-bottom:16px;">
          <div class="kpi inspectable" onclick="inspectKey('kpi_missions')"><div class="kpi-lbl">Total Missions</div><div class="kpi-val" id="cc-missions">0</div><div class="kpi-sub" id="cc-failed">0 failed</div></div>
          <div class="kpi inspectable" onclick="inspectKey('cc_usage')"><div class="kpi-lbl">Est. Tokens</div><div class="kpi-val" id="cc-tokens">0</div><div class="kpi-sub" id="cc-cost">$0.00000 est. cost</div></div>
          <div class="kpi inspectable" onclick="inspectKey('cc_usage')"><div class="kpi-lbl">Avg Latency</div><div class="kpi-val" id="cc-lat">0 ms</div><div class="kpi-sub">Across completed runs</div></div>
          <div class="kpi inspectable" onclick="inspectKey('cc_ints')"><div class="kpi-lbl">Integrations</div><div class="kpi-val" id="cc-ints">0 / 0</div><div class="kpi-sub">Authorized for agents</div></div>
        </div>

        <div class="grid-2" style="margin-bottom:16px;">
          <div class="card">
            <h3>Integrations &amp; Permissions</h3>
            <p style="margin-bottom:10px;">Click Revoke to immediately block agents from using a tool in this workspace.</p>
            <div id="int-list"></div>
          </div>

          <div class="card">
            <h3>Model &amp; Oversight Policy</h3>
            <label class="fl">Preferred Provider</label>
            <select id="pol-provider">
              <option value="auto">Auto (Free-First Routing)</option>
              <option value="gemini">Google Gemini</option>
              <option value="groq">Groq</option>
              <option value="openrouter">OpenRouter</option>
              <option value="ollama">Ollama Local</option>
            </select>
            <label class="fl">Model Override (optional)</label>
            <input id="pol-model" placeholder="e.g., gemini-2.5-flash" />
            <div class="check-row">
              <label><input type="checkbox" id="pol-fallback" checked /> Enable provider fallback</label>
              <label><input type="checkbox" id="pol-appr" checked /> Require approval for sensitive actions</label>
            </div>
            <div class="row" style="margin-top:12px;">
              <button class="btn btn-accent btn-sm" onclick="saveModelPolicy()">Save Policy</button>
              <button class="btn btn-outline btn-sm" onclick="inspectKey('cc_policy')">About Policy</button>
            </div>

            <h3 style="margin-top:22px;">Evaluation Suite</h3>
            <div class="row" style="margin:8px 0;">
              <button class="btn btn-outline btn-sm" onclick="runEval(true)">Dry-Run Check</button>
              <button class="btn btn-primary btn-sm" onclick="runEval(false)">Run Live Evals</button>
            </div>
            <div id="cc-evals"></div>
          </div>
        </div>

        <div class="grid-2" style="align-items:start;">
          <div class="card">
            <h3>Team &amp; Roles (RBAC)</h3>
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
              <button class="btn btn-outline btn-sm" onclick="inspectKey('cc_rbac')">Explain Roles</button>
            </div>
            <div id="mem-list"></div>
          </div>

          <div class="card">
            <div class="row" style="justify-content:space-between;margin-bottom:10px;">
              <h3 style="margin:0;">Audit Log</h3>
              <button class="btn btn-outline btn-sm" onclick="loadControlCenter()">Refresh</button>
            </div>
            <div id="audit-list"></div>
          </div>
        </div>
      </section>

      <!-- 9. BRAND SYSTEM -->
      <section class="view" id="view-brand">
        <div class="eyebrow">Phase 1 Foundation</div>
        <h2 class="page-title">KRICHVORA Brand System</h2>
        <p class="page-sub">Restrained dark charcoal, metallic silver wordmark, geometric K symbol, and selective violet orbital accent. Legal clearance pending before commercial release.</p>
        <div class="grid-4">
          <div class="card inspectable" onclick="inspectKey('brand_wordmark')"><div style="background:#090a0f;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-wordmark.svg" style="max-height:48px;max-width:100%;" alt="Wordmark" /></div><strong>Primary Wordmark</strong><p>Metallic silver lockup · <a href="/brand/krichvora-wordmark.svg" target="_blank" onclick="event.stopPropagation()" style="color:var(--violet-text);">SVG</a></p></div>
          <div class="card inspectable" onclick="inspectKey('brand_dark')"><div style="background:#090a0f;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-dark.svg" style="max-height:48px;" alt="Dark mark" /></div><strong>Symbol — Dark</strong><p>Icon &amp; favicon · <a href="/brand/krichvora-mark-dark.svg" target="_blank" onclick="event.stopPropagation()" style="color:var(--violet-text);">SVG</a></p></div>
          <div class="card inspectable" onclick="inspectKey('brand_light')"><div style="background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-light.svg" style="max-height:48px;" alt="Light mark" /></div><strong>Symbol — Light</strong><p>Light surfaces · <a href="/brand/krichvora-mark-light.svg" target="_blank" onclick="event.stopPropagation()" style="color:var(--violet-text);">SVG</a></p></div>
          <div class="card inspectable" onclick="inspectKey('brand_mono')"><div style="background:#f8fafc;border:1px solid var(--border);border-radius:8px;padding:18px;text-align:center;margin-bottom:10px;"><img src="/brand/krichvora-mark-mono.svg" style="max-height:48px;" alt="Mono mark" /></div><strong>Monochrome Mark</strong><p>Single-color · <a href="/brand/krichvora-mark-mono.svg" target="_blank" onclick="event.stopPropagation()" style="color:var(--violet-text);">SVG</a></p></div>
        </div>
      </section>
    </main>

        <footer>
          <div class="footer-inner">
            <span><strong>KRICHVORA</strong> — AI Workforce Platform</span>
            <div class="row">
              <a href="/about" class="public-link">About &amp; FAQ</a>
              <a href="/privacy" class="public-link">Privacy Policy</a>
              <a href="/terms" class="public-link">Terms</a>
              <a href="/contact" class="public-link">Contact</a>
            </div>
          </div>
        </footer>
      </div>
    </div>
  </div>

  <!-- Right-Side Interactive Tool Inspector Drawer -->
  <div class="inspector-backdrop" id="inspector-backdrop" onclick="closeInspector()"></div>
  <aside class="inspector-drawer" id="inspector-drawer" aria-label="Tool description and guide" aria-hidden="true" inert>
    <div class="insp-head">
      <div>
        <div class="eyebrow" id="insp-cat" style="margin-bottom:3px;">Tool Guide</div>
        <h3 class="insp-title" id="insp-title">Select any tool or item</h3>
      </div>
      <button class="insp-close" onclick="closeInspector()" aria-label="Close guide">×</button>
    </div>
    <div class="insp-body" id="insp-body">
      <p class="insp-summary">Click any card, workflow, agent, stage, integration, dataset, or validation item anywhere in the platform to see what it does and how it works.</p>
    </div>
    <div class="insp-foot" id="insp-foot"></div>
  </aside>

  <!-- Modals -->
  <div class="modal-bg" id="ws-modal" onclick="if(event.target===this)closeModals()">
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

  <div class="modal-bg" id="auth-modal" onclick="if(event.target===this)closeModals()">
    <div class="modal">
      <h3 style="margin:0 0 10px;">Account Access</h3>
      <p style="font-size:12.5px;color:var(--text-muted);margin:0 0 8px;">Create a private workspace or sign in to an existing account.</p>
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

  <div class="modal-bg" id="confirm-modal" onclick="if(event.target===this)closeConfirm()">
    <div class="modal" role="dialog" aria-modal="true" aria-labelledby="confirm-title">
      <h3 id="confirm-title" style="margin:0 0 8px;">Confirm action</h3>
      <p id="confirm-text" style="font-size:13px;color:var(--text-secondary);margin:0 0 18px;"></p>
      <div class="row" style="justify-content:flex-end;">
        <button type="button" class="btn btn-outline btn-sm" onclick="closeConfirm()">Cancel</button>
        <button type="button" class="btn btn-danger btn-sm" id="confirm-ok-btn" onclick="runConfirm()">Confirm</button>
      </div>
    </div>
  </div>

  <div class="toast" id="toast" role="status"></div>

  <script>
    let WORKSPACES = [];
    let CURRENT_USER = null;
    let ACTIVE_WS = localStorage.getItem('kv_ws') || '';
    let AUTH_TOKEN = localStorage.getItem('kv_token') || '';
    let GATE_MODE = 'login';
    let CONFIRM_CB = null;
    let CACHED_MEMBERS = [];
    let WORKFLOWS = {};
    let ACTIVE_WF = 'music_store';
    let ACTIVE_WF_THREAD = null;
    let ACTIVE_MISSION_ID = null;
    let WF_STEP_COUNT = 0;
    let WF_RAW_TEXT = '';
    let WF_SHOW_RAW = false;
    let CACHED_AGENTS = { builtin: [], custom: [] };
    let CACHED_DOCS = [];
    let CACHED_INTS = [];
    let CACHED_P3 = null;
    let LAST_PAPERS = [];
    let LAST_LIVE = [];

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

    /* ---- Plain-English Right-Side Tool Guide Catalog ---- */
    const TOOL_CATALOG = {
      platform_overview: {
        cat: 'Overview', title: 'How KRICHVORA Works', badge: 'AI Workforce', badgeCls: 'violet',
        summary: 'Instead of one basic chat window, KRICHVORA coordinates specialized AI agents, private workspace documents, live free research tools, and human approvals.',
        steps: [
          'Choose a workspace so business docs and permissions stay separate.',
          'Give a goal in Mission Engine or select a specialist team in Workforce Studio.',
          'Agents retrieve context, complete subtasks, and verify claims.',
          'Review sensitive actions, then export the finished deliverable.'
        ],
        outputs: ['Structured briefs, reports, plans, and email drafts', 'Step-by-step execution trace', 'Source citations and verification badges'],
        tags: ['Human Oversight', 'Free-First AI Models', 'Isolated Workspaces'],
        action: { label: 'Launch Mission Engine', fn: () => switchView('missions') }
      },
      tool_missions: {
        cat: 'Core Tool', title: 'Mission Engine', badge: '9-Stage', badgeCls: 'ok',
        summary: 'Runs a single plain-English objective from start to finish with planning, verification, optional human approval, and exportable deliverables.',
        steps: [
          'Reads your objective and detects the task type.',
          'Builds a clear execution plan and chooses the right agent and AI model.',
          'Pulls workspace knowledge and authorized tools to produce a draft.',
          'Verifies quality, pauses if approval is enabled, saves a record, and enables .md/.txt/.json export.'
        ],
        outputs: ['Verified executive report, brief, email draft, action plan, or checklist', 'Saved mission history entry', 'Downloadable .md, .txt, and .json files'],
        tags: ['SQLite Persisted', 'Exportable', 'RBAC Protected'],
        action: { label: 'Open Mission Engine', fn: () => switchView('missions') }
      },
      tool_studio: {
        cat: 'Core Tool', title: 'Workforce Studio', badge: '6 Live Teams', badgeCls: 'violet',
        summary: 'Interactive multi-agent workbench where you watch live routing decisions, handoffs, tool calls, memory updates, and human approval pauses in real time.',
        steps: [
          'Select one of 6 live teams from the top rail.',
          'Pick a quick preset or write your own prompt.',
          'Click Run Workflow to stream every agent step live.',
          'Reply, approve, edit, or reject whenever the workflow pauses for you.'
        ],
        outputs: ['Real-time SSE execution timeline', 'Formatted Markdown or raw deliverable', 'Saved recent session threads'],
        tags: ['Streaming', 'HITL Approvals', 'Preset Scenarios'],
        action: { label: 'Open Workforce Studio', fn: () => switchView('studio') }
      },
      tool_agents: {
        cat: 'Builder & Library', title: 'Agents & Registry', badge: '10 Graphs', badgeCls: 'ok',
        summary: 'Use ready-made specialist modules, build your own reusable custom agents, and browse all 10 underlying execution graphs.',
        steps: [
          'Define a custom agent name, purpose, instructions, and model policy.',
          'Choose allowed tools (Knowledge, Web Search, Export) and approval rules.',
          'Share it with your workspace or keep it private.',
          'Run it directly inside Mission Engine or launch built-in graphs in Studio.'
        ],
        outputs: ['Reusable workspace agents', 'Scoped visibility (private or team-shared)', 'Quick launcher for all registered workflows'],
        tags: ['Custom Prompts', 'Tool Scoping', 'Workspace Isolated'],
        action: { label: 'Open Agents & Registry', fn: () => switchView('agents') }
      },
      tool_kb: {
        cat: 'Context & RAG', title: 'Workspace Knowledge Base', badge: 'Tenant Isolated', badgeCls: 'ok',
        summary: 'Stores private documents, policies, SOPs, and notes strictly inside the selected workspace so agents answer using your real context with citations.',
        steps: [
          'Upload a .txt, .md, .csv, or .json file or paste text directly.',
          'Load one-click starter packs (SOPs, KRICHVORA Docs, or 8 Free Datasets).',
          'KRICHVORA chunks and indexes content strictly under the active workspace ID.',
          'Agents retrieve matching chunks with citation scores while zero data leaks across workspaces.'
        ],
        outputs: ['Chunked searchable index', 'Cited context snippets', 'One-click pack ingestion'],
        tags: ['Private per Workspace', 'Revocable Access', 'Zero Leakage'],
        action: { label: 'Open Knowledge Base', fn: () => switchView('knowledge') }
      },
      tool_search: {
        cat: 'Zero-Key Tool', title: 'Web Search', badge: 'Free · No Key', badgeCls: 'violet',
        summary: 'Retrieves external web context automatically using DuckDuckGo, Instant Answer API, documentation fallback, and Wikipedia.',
        steps: [
          'Enter any question or click a quick topic chip.',
          'Simplifies the query and checks live free web sources.',
          'Falls back cleanly to documentation or Wikipedia if needed.',
          'Upgrades automatically to Tavily if you add a Tavily API key.'
        ],
        outputs: ['Clickable external source cards', 'Snippets ready for agent grounding'],
        tags: ['No API Key', 'Auto Fallback', 'Revocable'],
        action: { label: 'Open Web Search', fn: () => switchView('knowledge') }
      },
      tool_papers: {
        cat: 'Open Access', title: 'arXiv & OpenAlex Papers', badge: 'Academic', badgeCls: 'violet',
        summary: 'Finds free scholarly preprints and peer-reviewed research metadata directly from arXiv and OpenAlex with zero API key.',
        steps: [
          'Enter a research or market topic and pick All, arXiv, or OpenAlex.',
          'Review titles, authors, publication years, and summaries.',
          'Click Save to KB on any paper to index it into your active workspace.'
        ],
        outputs: ['Structured paper summaries with source links', 'One-click Knowledge Base import'],
        tags: ['Zero API Key', 'Revocable', 'Citations'],
        action: { label: 'Search Papers', fn: () => switchView('knowledge') }
      },
      tool_live: {
        cat: 'Live Data Hub', title: 'Live Public Data Feeds', badge: '5 Sources', badgeCls: 'ok',
        summary: 'Fetches real-time public data from Hacker News, Europe PMC, public RSS/Atom feeds, World Bank Open Data, and SEC EDGAR filings.',
        steps: [
          'Choose a live source or tap a quick preset chip.',
          'Enter an optional filter, ticker (e.g., MSFT), or public RSS URL.',
          'Review live results (protected by SSRF checks against private IPs).',
          'Save useful items straight into your workspace Knowledge Base.'
        ],
        outputs: ['Current startup trends, filings, research, and macro metrics', 'SSRF-safe RSS ingestion', 'One-click KB import'],
        tags: ['Zero API Key', 'SSRF Guarded', 'Revocable'],
        action: { label: 'Open Live Feeds', fn: () => switchView('knowledge') }
      },
      tool_memory: {
        cat: 'State & Continuity', title: 'Persistent Memory', badge: '3 Stores', badgeCls: 'ok',
        summary: 'Retains useful preferences, inbox notes, and strategy takeaways across separate sessions so agents do not start from scratch every time.',
        steps: [
          'Executive Inbox saves user-confirmed email handling notes.',
          'Customer Operations saves verified customer preferences.',
          'Strategy & Content saves approved takeaways in its store.',
          'Inspect raw JSON anytime for complete transparency.'
        ],
        outputs: ['Inbox notes list', 'Customer profile cards', 'Strategy context store'],
        tags: ['Cross-Thread', 'Transparent JSON', 'Editable by Runs'],
        action: { label: 'Open Memory', fn: () => switchView('memory') }
      },
      tool_validation: {
        cat: 'Phase 3', title: 'Market Validation Workbench', badge: 'Honest 0/20', badgeCls: 'warn',
        summary: 'Tracks real customer discovery interviews, hypotheses H1–H5, weighted opportunity scores, and pilot designs without ever inventing synthetic data.',
        steps: [
          'Confirm participant consent before saving any interview record.',
          'Track progress across 4 segments (5 interviews each = 20 total).',
          'Link real interview IDs to H1–H5 hypotheses and score 3 entry points (1–5).',
          'Export an honest .md or .json Decision Report (GO / REVISE / PENDING).'
        ],
        outputs: ['18-field consent-gated interview register', 'Weighted opportunity comparison', '14-field pilot design tracker & report'],
        tags: ['No Fake Data', 'Workspace Isolated', 'RBAC Protected'],
        action: { label: 'Open Validation (P3)', fn: () => switchView('validation') }
      },
      tool_control: {
        cat: 'Governance', title: 'Business Control Center', badge: 'RBAC + Audit', badgeCls: 'ok',
        summary: 'Central place to control tool access, manage team roles, set model preferences, run quality evaluations, and inspect security audit logs.',
        steps: [
          'Revoke or reconnect any integration (blocks agent calls immediately).',
          'Assign roles (Member, Reviewer, Manager, Admin, Owner).',
          'Configure preferred free-first AI provider and approval policy.',
          'Review token estimates, latency, eval results, and every audit action.'
        ],
        outputs: ['Revocable tool permissions', 'Audit & denied-access trail', 'Live usage & evaluation metrics'],
        tags: ['403 Enforcement', 'Audit Logging', 'Live Revocation'],
        action: { label: 'Open Control Center', fn: () => switchView('control') }
      },
      pillar_coord: {
        cat: 'Operating Principle 01', title: 'Coordinated Execution', badge: 'Multi-Agent', badgeCls: 'violet',
        summary: 'Rather than asking one prompt to do everything, KRICHVORA breaks work across specialized agents that pass context cleanly between steps.',
        steps: ['A supervisor or planner routes each subtask.', 'Specialists call only authorized tools.', 'Results merge into one structured deliverable.'],
        outputs: ['Higher consistency on multi-step work', 'Clear responsibility per step'], tags: ['Mission Engine', 'Workforce Studio']
      },
      pillar_verify: {
        cat: 'Operating Principle 02', title: 'Verified Outputs', badge: 'Grounded', badgeCls: 'ok',
        summary: 'Before finishing, KRICHVORA checks retrieval quality, source grounding, and structural completeness so you can trust what gets delivered.',
        steps: ['Checks whether retrieved documents are relevant.', 'Runs grounding/verification checks on outputs.', 'Attaches source citations and evaluation scores.'],
        outputs: ['Verification score badges', 'Clickable citations & eval reports'], tags: ['Self-Corrective RAG', 'Eval Suite']
      },
      pillar_hitl: {
        cat: 'Operating Principle 03', title: 'Human Oversight', badge: 'Safety Gate', badgeCls: 'warn',
        summary: 'Consequential actions (emails, account lookups, content writes, or flagged missions) pause automatically so a person decides what happens next.',
        steps: ['Execution pauses with full context preview.', 'Authorized reviewer clicks Approve, Edit, or Reject.', 'Decision is recorded inside the audit log.'],
        outputs: ['Safe human-in-the-loop checkpoints', 'Audit trail of approvals'], tags: ['Approve / Edit / Reject', 'RBAC Gated']
      },
      pillar_iso: {
        cat: 'Operating Principle 04', title: 'Private & Tracked', badge: 'Security', badgeCls: 'ok',
        summary: 'Every workspace keeps its own documents, custom agents, missions, validation records, and integrations strictly separated.',
        steps: ['Queries always filter by active workspace ID.', 'Revoking an integration returns 403 immediately.', 'Role checks log denied attempts for owners.'],
        outputs: ['Zero cross-workspace leakage', 'Full action audit log'], tags: ['Tenant Isolation', 'Audit Log']
      },
      flow_1: {
        cat: 'Step 01', title: 'Describe the Outcome', badge: 'Input', badgeCls: 'violet',
        summary: 'Start with simple English—no coding or complex prompt engineering needed.',
        steps: ['Pick a ready-made format (Report, Brief, Email, Plan, Checklist).', 'Optionally choose a custom or built-in agent.', 'Turn on human approval if the task is sensitive.'],
        outputs: ['Structured mission request'], tags: ['Simple English', 'Presets'],
        action: { label: 'Try Mission Engine', fn: () => switchView('missions') }
      },
      flow_2: {
        cat: 'Step 02', title: 'Agents Work & Verify', badge: 'Execution', badgeCls: 'violet',
        summary: 'KRICHVORA orchestrates agents, pulls authorized context, and checks the answer before handing it back.',
        steps: ['Retrieves relevant chunks from your workspace KB.', 'Searches free external web/academic feeds when needed.', 'Grades outputs for completeness and grounding.'],
        outputs: ['Live step-by-step trace', 'Verified draft with citations'], tags: ['Free-First Routing', 'Live Trace'],
        action: { label: 'Watch Live Studio', fn: () => switchView('studio') }
      },
      flow_3: {
        cat: 'Step 03', title: 'Review, Approve & Export', badge: 'Delivery', badgeCls: 'ok',
        summary: 'You stay in control of the final output and can save or share clean files instantly.',
        steps: ['Inspect verification badges and citations.', 'Approve, edit inline, or reject if paused.', 'Download as Markdown (.md), Text (.txt), or JSON (.json).'],
        outputs: ['Clean final deliverable', 'Saved execution record'], tags: ['Exports', 'Audit Trail'],
        action: { label: 'Open Control Center', fn: () => switchView('control') }
      },
      kpi_missions: { cat: 'Metric', title: 'Completed Missions', badge: 'Workspace KPI', badgeCls: 'ok', summary: 'Counts how many 9-stage missions have finished in the active workspace, plus how many are paused awaiting human review.', steps: ['Runs increment this counter after Stage 8 delivery.', 'Paused runs appear under awaiting approval until decided.'], outputs: ['Throughput snapshot'], tags: ['Scoped to Workspace'], action: { label: 'View Missions', fn: () => switchView('missions') } },
      kpi_docs: { cat: 'Metric', title: 'Knowledge Docs', badge: 'Tenant Isolated', badgeCls: 'ok', summary: 'Total documents indexed inside this workspace only. Other workspaces never see these files.', steps: ['Add files or paste notes in Knowledge & Search.', 'One-click starter packs load SOPs, docs, and free datasets.'], outputs: ['Private RAG document count'], tags: ['Private Context'], action: { label: 'Manage Docs', fn: () => switchView('knowledge') } },
      kpi_agents: { cat: 'Metric', title: 'Agents & Graphs', badge: 'Registry', badgeCls: 'violet', summary: 'Combined total of the 10 built-in execution graphs plus any custom agents created in this workspace.', steps: ['Built-in workflows provide core capabilities.', 'Custom agents add tailored team workflows.'], outputs: ['Active workforce capacity'], tags: ['10 Built-in + Custom'], action: { label: 'Browse Agents', fn: () => switchView('agents') } },
      kpi_eval: { cat: 'Metric', title: 'Evaluation Score', badge: 'Quality', badgeCls: 'ok', summary: 'Average score from the latest automated test run verifying grounding, routing, and tool wiring.', steps: ['Run Dry-Run Check offline anytime.', 'Run Live Evals to verify live LLM responses.'], outputs: ['Percentage quality signal'], tags: ['Automated Checks'], action: { label: 'Open Control Center', fn: () => switchView('control') } },
      cap_workspaces: { cat: 'Capability', title: 'Individual & Business Workspaces', badge: 'Isolated', badgeCls: 'ok', summary: 'Switch between personal and team workspaces. Documents, agents, missions, and validation notes never bleed across tenants.', steps: ['Click + Workspace in the header to create a new space.', 'Sign In / Register to get your own private isolated space.'], outputs: ['Clean data boundaries'], tags: ['Multi-Tenant'], action: { label: 'Create Workspace', fn: () => openWsModal() } },
      cc_usage: { cat: 'Analytics', title: 'Usage, Tokens & Latency', badge: 'Observability', badgeCls: 'violet', summary: 'Shows estimated token volume, approximate cost, and average completion speed across missions in this workspace.', steps: ['Calculated automatically after each mission run.', 'Helps compare providers and control usage.'], outputs: ['Token, cost, and speed snapshot'], tags: ['Cost Visibility'] },
      cc_ints: { cat: 'Security', title: 'Integrations & Revocation', badge: 'Live Gate', badgeCls: 'ok', summary: 'Tracks how many tools agents are allowed to call in this workspace. Revoking a tool blocks it immediately with HTTP 403.', steps: ['Toggle any tool between Connected and Revoked.', 'All agent calls and API endpoints honor the new state immediately.'], outputs: ['Active tool permission count'], tags: ['Instant Revocation'] },
      cc_policy: { cat: 'Governance', title: 'Model & Oversight Policy', badge: 'Configurable', badgeCls: 'violet', summary: 'Sets the preferred free-first AI provider, fallback behavior, and whether sensitive actions require human approval.', steps: ['Leave provider on Auto for smart free-first routing.', 'Turn on fallback so outages fail over smoothly.', 'Require human approval for external actions.'], outputs: ['Saved workspace runtime policy'], tags: ['Free-First', 'Fallback Safe'] },
      cc_rbac: { cat: 'Security', title: 'Team Roles (RBAC)', badge: '5 Roles', badgeCls: 'ok', summary: 'Controls who can run missions, edit knowledge, approve sensitive actions, revoke tools, manage members, or view audit logs.', steps: ['Member: run missions and view basic data.', 'Reviewer: approve/edit/reject paused items.', 'Manager / Admin / Owner: manage knowledge, tools, members, and audits.'], outputs: ['Least-privilege access control'], tags: ['403 Denied Logging'] },
      p3_recurring: { cat: 'Phase 3 Target', title: 'Recurring Problems (12+ Target)', badge: 'Evidence', badgeCls: 'violet', summary: 'Tracks how many interviewed participants shared a concrete, recent, recurring workflow problem—not vague wishes.', steps: ['Check Recurring problem only when a real example is documented.', 'Denominator updates automatically against completed interviews.'], outputs: ['Honest ratio (X of N completed)'], tags: ['Discovery Threshold'] },
      p3_proto: { cat: 'Phase 3 Target', title: 'Prototype Reviews (8+ Target)', badge: 'Evidence', badgeCls: 'violet', summary: 'Counts participants who agreed to review or test a relevant prototype—separate from polite compliments.', steps: ['Record exact prototype commitment in Willingness to Test.', 'Track scheduled review dates under Agreed Next Step.'], outputs: ['Prototype demand evidence'], tags: ['Discovery Threshold'] },
      p3_pilot: { cat: 'Phase 3 Target', title: 'Pilot Commitments (3+ Target)', badge: 'Evidence', badgeCls: 'warn', summary: 'Tracks real organizations willing to discuss or run a narrow, measurable pilot (paid or unpaid).', steps: ['Record the workflow, baseline, success metric, and owner.', 'Keep paid vs unpaid vs discussion status clearly separated.'], outputs: ['Pilot readiness evidence'], tags: ['Discovery Threshold'] },
      brand_wordmark: { cat: 'Brand Asset', title: 'Primary Wordmark', badge: 'SVG', badgeCls: 'violet', summary: 'Metallic silver KRICHVORA wordmark built for dark charcoal surfaces without extra symbols or clutter.', steps: ['Use on dark hero, header, and presentation covers.', 'Maintain clear space around the letterforms.'], outputs: ['Scalable SVG lockup'], tags: ['No ® Symbol'] },
      brand_dark: { cat: 'Brand Asset', title: 'Symbol — Dark', badge: 'SVG', badgeCls: 'violet', summary: 'Geometric K symbol with selective violet orbital accent, tuned for dark interfaces and favicons.', steps: ['Used as the live app icon and header mark.'], outputs: ['Favicon & dark app icon'], tags: ['Dark Surfaces'] },
      brand_light: { cat: 'Brand Asset', title: 'Symbol — Light', badge: 'SVG', badgeCls: 'ok', summary: 'High-contrast KRICHVORA symbol tailored for white documents, decks, and light surfaces.', steps: ['Use on light PDF reports or email signatures.'], outputs: ['Light-mode SVG mark'], tags: ['Light Surfaces'] },
      brand_mono: { cat: 'Brand Asset', title: 'Monochrome Mark', badge: 'SVG', badgeCls: 'ok', summary: 'Single-color vector mark for stamps, invoices, watermarks, or tight print constraints.', steps: ['Use where color accents are unavailable.'], outputs: ['Print-safe single color SVG'], tags: ['Minimal'] },
    };

    const STAGE_INFO = [
      { n: 1, title: '1. Input', summary: 'Captures your plain-English objective, target format, and selected agent inside the active workspace.', steps: ['Checks workspace ID and user permissions.', 'Creates a tracked mission record in SQLite.'] },
      { n: 2, title: '2. Intent', summary: 'Identifies what kind of work is requested (research, email, analysis, checklist, or sensitive action).', steps: ['Scans for external or sensitive keywords.', 'Decides whether extra approval checks should apply.'] },
      { n: 3, title: '3. Plan', summary: 'Breaks the mission into clear steps before any AI generation starts.', steps: ['Lists retrieval, synthesis, verification, and delivery actions.', 'Keeps the workflow transparent and auditable.'] },
      { n: 4, title: '4. Agent & Model', summary: 'Chooses the best specialist agent and available free-first AI provider/model.', steps: ['Respects custom agent overrides and workspace policy.', 'Falls back cleanly if a primary provider is unavailable.'] },
      { n: 5, title: '5. Controlled Execution', summary: 'Runs the work using only authorized tools and workspace-isolated knowledge.', steps: ['Checks integration permissions before calling KB/search.', 'Drafts the requested deliverable format.'] },
      { n: 6, title: '6. Verification', summary: 'Checks output completeness, length, structure, and source grounding.', steps: ['Produces a verification score and pass/review badges.', 'Lists all source citations used in the answer.'] },
      { n: 7, title: '7. Human Approval', summary: 'Pauses if the mission is sensitive or you enabled approval, letting an authorized reviewer decide.', steps: ['Reviewer can Approve, Edit & Approve, or Reject.', 'Decisions require appropriate RBAC permissions.'] },
      { n: 8, title: '8. Delivery', summary: 'Releases the approved deliverable in readable Markdown with export buttons.', steps: ['Download cleanly as .md, .txt, or .json.', 'Respects file_export integration revocation.'] },
      { n: 9, title: '9. Record', summary: 'Stores the mission, steps, token estimate, latency, and audit trail in the workspace history.', steps: ['Updates KPIs and analytics automatically.', 'Allows inspecting past missions anytime.'] },
    ];

    const WF_INFO = {
      music_store: {
        summary: 'A multi-agent customer support team with account verification, persistent customer preferences, and specialist catalog/invoice routing.',
        steps: ['Verifies customer account ID or email (pauses for input if missing).', 'Loads saved customer music preferences from memory.', 'Supervisor routes to Catalog Agent or Invoice Agent.', 'Saves updated preferences back into memory.'],
        outputs: ['Accurate catalog lookups & invoice history', 'Updated customer preference profile'],
        tags: ['Supervisor Pattern', 'Memory', 'HITL Verification']
      },
      research: {
        summary: 'Parallel deep-research team that clarifies vague requests, dispatches focused researchers using free web sources, and writes a cited brief.',
        steps: ['Clarifier asks follow-ups if the prompt is too broad.', 'Lead supervisor splits questions into research subtasks.', 'Parallel researchers gather free web & wiki evidence.', 'Writer synthesizes a structured report with sources.'],
        outputs: ['Structured research brief with citations', 'Parallel evidence trace'],
        tags: ['Parallel Subagents', 'Free Web Search', 'Clarifier']
      },
      deep_agent: {
        summary: 'Content and strategy studio combining a main planner, research subagent, reusable writing skills, and human approval before saving outputs.',
        steps: ['Plans deliverables using reusable skills (LinkedIn / X post writers).', 'Calls research subagent or think tool as needed.', 'Pauses for human approval before writing memory/files.', 'Saves polished content deliverable.'],
        outputs: ['Channel-ready posts & strategy memos', 'Approved context notes'],
        tags: ['Subagents', 'Skills', 'Approval Gate']
      },
      email: {
        summary: 'Executive inbox triage assistant that decides whether to Ignore, Notify, or Respond, learns from your feedback, and asks before sending.',
        steps: ['Loads past inbox handling rules from memory.', 'Classifies email urgency and response action.', 'Pauses for human review/reply on important messages.', 'Updates inbox memory so future runs follow your style.'],
        outputs: ['Triage decision & draft reply', 'Persistent inbox preference notes'],
        tags: ['Triage', 'Feedback Memory', 'HITL Reply']
      },
      rag: {
        summary: 'Self-Corrective RAG workflow that retrieves docs, grades relevance, generates answers, and checks for hallucinations before responding.',
        steps: ['Retrieves candidate documents from docs/free search.', 'Grades whether each source actually helps answer the question.', 'Generates a concise answer grounded in approved text.', 'Checks for unsupported claims and rewrites if needed.'],
        outputs: ['Grounded, citation-backed Q&A'],
        tags: ['Relevance Grading', 'Hallucination Check', 'Verified']
      },
      assistant: {
        summary: 'Lightweight tool-calling assistant that demonstrates live API lookup (weather) plus simple recommendation tooling.',
        steps: ['Reads your question and picks the required tool.', 'Executes live coordinate weather lookup or recommender.', 'Returns a clean plain-English summary.'],
        outputs: ['Live weather data + personalized suggestion'],
        tags: ['Tool Calling', 'Fast Demo']
      },
    };

    const OPP_INFO = {
      research_reporting: {
        title: 'Business Research & Reporting',
        summary: 'Define a research goal, gather authorized sources, verify claims, and deliver a cited brief for review.',
        steps: ['Collect internal docs + free public sources.', 'Analyze evidence and check grounding.', 'Generate formatted report with citations.'],
        outputs: ['Decision-ready cited research briefs']
      },
      operations_automation: {
        title: 'Business Operations Automation',
        summary: 'Coordinate recurring internal tasks, chase missing details, request human approvals, and keep a clean execution record.',
        steps: ['Trigger or describe a recurring process.', 'Route subtasks across tools and owners.', 'Pause exceptions/approvals for review.'],
        outputs: ['Completed internal workflow with audit trail']
      },
      customer_support: {
        title: 'Customer Support Workforce',
        summary: 'Understand customer requests, fetch approved policy knowledge, draft or answer safely, and escalate sensitive cases.',
        steps: ['Verify customer context and intent.', 'Retrieve approved SOP/policy snippets.', 'Draft response or escalate to human reviewer.'],
        outputs: ['Faster, policy-accurate support handling']
      }
    };

    const MEM_INFO = {
      inbox: {
        cat: 'Persistent Memory', title: 'Executive Inbox Notes', badge: 'JSON Store', badgeCls: 'ok',
        summary: 'Remembers your preferences from past email triage runs (for example, which senders to ignore or notify).',
        steps: ['Saved when Executive Inbox learns a feedback note.', 'Loaded automatically on the next email run.'],
        outputs: ['Consistent inbox triage style']
      },
      customer: {
        cat: 'Persistent Memory', title: 'Customer Profiles', badge: 'InMemoryStore', badgeCls: 'violet',
        summary: 'Stores preferences learned during verified Customer Operations sessions (such as favorite music genres).',
        steps: ['Read after account verification.', 'Updated automatically after each session.'],
        outputs: ['Personalized follow-up recommendations']
      },
      strategy: {
        cat: 'Persistent Memory', title: 'Strategy Context Store', badge: 'Approval Gated', badgeCls: 'ok',
        summary: 'Holds approved notes and takeaways saved by the Strategy & Content (Deep Agent) team.',
        steps: ['Written only after human approval when gated.', 'Available for reference across threads.'],
        outputs: ['Shared strategic context']
      }
    };

    const OVERVIEW_TOOLS = [
      { key: 'tool_missions', badge: '9-Stage', cls: 'ok', title: 'Mission Engine', desc: 'One goal in, verified & exportable deliverable out.' },
      { key: 'tool_studio', badge: '6 Teams', cls: 'violet', title: 'Workforce Studio', desc: 'Live streaming multi-agent handoffs with approvals.' },
      { key: 'tool_agents', badge: '10 Graphs', cls: 'ok', title: 'Agents & Registry', desc: 'Build custom agents or run ready-made modules.' },
      { key: 'tool_kb', badge: 'Isolated', cls: 'ok', title: 'Knowledge Base', desc: 'Private workspace docs plus 17 starter datasets.' },
      { key: 'tool_search', badge: 'No Key', cls: 'violet', title: 'Web & Papers', desc: 'Free DuckDuckGo, Wikipedia, arXiv & OpenAlex.' },
      { key: 'tool_live', badge: '5 Feeds', cls: 'ok', title: 'Live Public Data', desc: 'HN, Europe PMC, RSS, World Bank & SEC EDGAR.' },
      { key: 'tool_memory', badge: '3 Stores', cls: 'ok', title: 'Persistent Memory', desc: 'Cross-session notes for inbox, customers & strategy.' },
      { key: 'tool_validation', badge: 'Phase 3', cls: 'warn', title: 'Market Validation', desc: 'Real interview register, H1–H5, scoring & pilots.' },
      { key: 'tool_control', badge: 'RBAC', cls: 'ok', title: 'Control Center', desc: 'Revoke tools, set roles, policies & inspect audits.' },
    ];

    /* ---- Utilities ---- */
    const esc = (s) => String(s ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
    const toast = (msg) => {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.classList.add('show');
      clearTimeout(toast._t);
      toast._t = setTimeout(() => el.classList.remove('show'), 2800);
    };

    const apiHeaders = () => {
      const h = { 'Content-Type': 'application/json' };
      if (AUTH_TOKEN) h['Authorization'] = `Bearer ${AUTH_TOKEN}`;
      if (ACTIVE_WS) h['X-Workspace-Id'] = ACTIVE_WS;
      return h;
    };

    function setGateMode(mode) {
      GATE_MODE = mode === 'register' ? 'register' : 'login';
      const isLogin = GATE_MODE === 'login';
      document.getElementById('gate-tab-login').setAttribute('aria-selected', String(isLogin));
      document.getElementById('gate-tab-register').setAttribute('aria-selected', String(!isLogin));
      document.getElementById('gate-title').textContent = isLogin ? 'Welcome back' : 'Create your account';
      document.getElementById('gate-sub').textContent = isLogin ? 'Sign in to access your workspace.' : 'Get a private workspace ready in seconds.';
      document.getElementById('gate-name-wrap').style.display = isLogin ? 'none' : 'block';
      document.getElementById('gate-pw').setAttribute('autocomplete', isLogin ? 'current-password' : 'new-password');
      document.getElementById('gate-pw').placeholder = isLogin ? 'Enter your password' : 'Create a password (min 6 chars)';
      document.getElementById('gate-submit-btn').textContent = isLogin ? 'Sign in' : 'Create account';
      setGateAlert('', '');
    }
    function setGateAlert(kind, msg) {
      const el = document.getElementById('gate-alert');
      if (!el) return;
      el.className = 'access-alert' + (msg ? ` show ${kind || 'err'}` : '');
      el.textContent = msg || '';
    }
    function lockToAccessGate(msg = '', kind = 'warn') {
      AUTH_TOKEN = ''; ACTIVE_WS = ''; CURRENT_USER = null; WORKSPACES = [];
      localStorage.removeItem('kv_token'); localStorage.removeItem('kv_ws');
      if (window.location.hash) history.replaceState(null, '', window.location.pathname + window.location.search);
      closeInspector(); closeModals(); closeSidebar();
      document.getElementById('user-popover')?.classList.remove('open');
      document.body.classList.add('auth-locked');
      setGateMode('login');
      setGateAlert(kind, msg);
      initGoogleGateState();
    }
    async function submitGateAuth(ev) {
      ev.preventDefault();
      const isLogin = GATE_MODE === 'login';
      const name = document.getElementById('gate-name').value.trim();
      const email = document.getElementById('gate-email').value.trim();
      const password = document.getElementById('gate-pw').value;
      if (!email || !email.includes('@')) { setGateAlert('err', 'Please enter a valid email address.'); return; }
      if (!isLogin && !name) { setGateAlert('err', 'Please enter your name.'); return; }
      if (password.length < (isLogin ? 1 : 6)) { setGateAlert('err', isLogin ? 'Please enter your password.' : 'Password must be at least 6 characters.'); return; }
      const btn = document.getElementById('gate-submit-btn');
      btn.disabled = true; btn.textContent = isLogin ? 'Signing in…' : 'Creating account…';
      setGateAlert('', '');
      try {
        const res = await fetch(`/api/auth/${GATE_MODE}`, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(isLogin ? { email, password } : { name, email, password }),
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.error || 'Authentication failed.');
        AUTH_TOKEN = data.token; ACTIVE_WS = data.active_workspace_id || '';
        CURRENT_USER = data.user || null;
        localStorage.setItem('kv_token', AUTH_TOKEN);
        if (ACTIVE_WS) localStorage.setItem('kv_ws', ACTIVE_WS);
        document.getElementById('gate-pw').value = '';
        await bootstrap();
        toast(isLogin ? 'Signed in.' : 'Account and private workspace created.');
      } catch (e) { setGateAlert('err', e.message); }
      finally { btn.disabled = false; btn.textContent = isLogin ? 'Sign in' : 'Create account'; }
    }
    function toggleUserMenu() {
      const pop = document.getElementById('user-popover');
      const open = pop.classList.toggle('open');
      document.getElementById('auth-btn').setAttribute('aria-expanded', String(open));
    }
    async function signOut() {
      try { if (AUTH_TOKEN) await fetch('/api/auth/logout', { method: 'DELETE', headers: apiHeaders() }); } catch {}
      lockToAccessGate('You have been signed out.', 'ok');
    }
    function requestConfirm(title, text, label, cb) {
      CONFIRM_CB = cb;
      document.getElementById('confirm-title').textContent = title;
      document.getElementById('confirm-text').textContent = text;
      document.getElementById('confirm-ok-btn').textContent = label || 'Confirm';
      document.getElementById('confirm-modal').classList.add('open');
    }
    function closeConfirm() { CONFIRM_CB = null; document.getElementById('confirm-modal').classList.remove('open'); }
    async function runConfirm() {
      const fn = CONFIRM_CB; closeConfirm();
      if (typeof fn === 'function') await fn();
    }

    async function api(url, opts = {}) {
      const resp = await fetch(url, { ...opts, headers: { ...apiHeaders(), ...(opts.headers || {}) } });
      const data = await resp.json().catch(() => ({}));
      if (resp.status === 401 && !url.startsWith('/api/auth/')) {
        const hadUser = !!CURRENT_USER;
        lockToAccessGate(hadUser ? 'Your session expired. Please sign in again.' : '', 'warn');
        const err = new Error('Your session expired. Please sign in again.');
        err.handled = true;
        throw err;
      }
      if (!resp.ok) throw new Error(data.error || `Request failed (${resp.status})`);
      return data;
    }

    async function downloadAuthed(url, fallbackName) {
      const resp = await fetch(url, { headers: apiHeaders() });
      if (resp.status === 401) {
        lockToAccessGate('Your session expired. Please sign in again.', 'warn');
        throw new Error('Session expired.');
      }
      if (!resp.ok) {
        const err = await resp.json().catch(() => ({ error: 'Export failed' }));
        throw new Error(err.error || 'Export failed');
      }
      const blob = await resp.blob();
      const objUrl = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = objUrl;
      a.download = fallbackName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(objUrl), 1000);
    }

    /* ---- Right-Side Tool Inspector Controller ---- */
    let ACTIVE_INSP_ACTION = null;
    let LAST_INSP_TRIGGER = null;
    function openInspector(item) {
      if (!item) return;
      if (!document.body.classList.contains('inspector-open') && document.activeElement && document.activeElement !== document.body) {
        LAST_INSP_TRIGGER = document.activeElement;
      }
      document.getElementById('insp-cat').textContent = item.cat || 'Tool Guide';
      document.getElementById('insp-title').textContent = item.title || 'Details';
      const badgeHtml = item.badge ? `<div style="margin-bottom:4px;"><span class="badge ${esc(item.badgeCls || '')}">${esc(item.badge)}</span></div>` : '';
      const stepsHtml = (item.steps || []).length
        ? `<div class="insp-section"><h5>How it works</h5><ol class="insp-steps">${item.steps.map((s, i) => `<li><span class="n">${i+1}</span><span>${esc(s)}</span></li>`).join('')}</ol></div>`
        : '';
      const outHtml = (item.outputs || []).length
        ? `<div class="insp-section"><h5>What you get</h5><ul class="insp-bullets">${item.outputs.map(o => `<li>${esc(o)}</li>`).join('')}</ul></div>`
        : '';
      const tagsHtml = (item.tags || []).length
        ? `<div class="insp-section"><h5>Highlights</h5><div class="row">${item.tags.map(t => `<span class="badge">${esc(t)}</span>`).join('')}</div></div>`
        : '';
      document.getElementById('insp-body').innerHTML = `${badgeHtml}<p class="insp-summary">${esc(item.summary || '')}</p>${stepsHtml}${outHtml}${tagsHtml}`;

      const foot = document.getElementById('insp-foot');
      ACTIVE_INSP_ACTION = item.action || null;
      if (item.action && item.action.label) {
        foot.innerHTML = `<button class="btn btn-accent btn-sm" style="flex:1;" onclick="runInspAction()">${esc(item.action.label)}</button><button class="btn btn-outline btn-sm" onclick="closeInspector()">Close</button>`;
      } else {
        foot.innerHTML = `<button class="btn btn-outline btn-sm" style="flex:1;" onclick="closeInspector()">Done</button>`;
      }
      const drawer = document.getElementById('inspector-drawer');
      drawer.removeAttribute('inert');
      drawer.setAttribute('aria-hidden', 'false');
      document.body.classList.add('inspector-open');
      document.getElementById('insp-toggle-btn').classList.add('active');
    }
    function runInspAction() {
      if (ACTIVE_INSP_ACTION && typeof ACTIVE_INSP_ACTION.fn === 'function') ACTIVE_INSP_ACTION.fn();
    }
    function closeInspector() {
      const drawer = document.getElementById('inspector-drawer');
      if (drawer.contains(document.activeElement)) {
        document.activeElement.blur();
        const ret = (LAST_INSP_TRIGGER && document.body.contains(LAST_INSP_TRIGGER))
          ? LAST_INSP_TRIGGER
          : document.getElementById('insp-toggle-btn');
        if (ret && typeof ret.focus === 'function') ret.focus();
      }
      LAST_INSP_TRIGGER = null;
      document.body.classList.remove('inspector-open');
      drawer.setAttribute('aria-hidden', 'true');
      drawer.setAttribute('inert', '');
      document.getElementById('insp-toggle-btn').classList.remove('active');
    }
    let ACTIVE_SECTION = 'overview';
    function toggleInspector() {
      if (document.body.classList.contains('inspector-open')) { closeInspector(); return; }
      const viewMap = {
        overview: 'platform_overview', missions: 'tool_missions', studio: 'tool_studio',
        agents: 'tool_agents', knowledge: 'tool_kb', memory: 'tool_memory',
        validation: 'tool_validation', control: 'tool_control', brand: 'brand_wordmark'
      };
      inspectKey(viewMap[ACTIVE_SECTION] || 'platform_overview');
    }
    function inspectKey(key) {
      const item = TOOL_CATALOG[key];
      if (item) openInspector(item);
    }
    function inspectStage(num) {
      const s = STAGE_INFO.find(x => x.n === num);
      if (!s) return;
      openInspector({ cat: 'Mission Stage', title: s.title, badge: `Stage ${num} / 9`, badgeCls: 'violet', summary: s.summary, steps: s.steps, tags: ['Mission Engine', 'Tracked'], action: { label: 'Open Mission Engine', fn: () => switchView('missions') } });
    }
    function inspectWorkflow(k) {
      const m = WORKFLOWS[k] || {};
      const info = WF_INFO[k] || {};
      const isCurrent = ACTIVE_SECTION === 'studio' && ACTIVE_WF === k;
      openInspector({
        cat: 'Multi-Agent Team',
        title: m.label || k,
        badge: m.tag || m.kind || 'Live Workflow',
        badgeCls: 'violet',
        summary: info.summary || m.description || 'Coordinated specialist workflow.',
        steps: info.steps || (m.pipeline || []).map(p => `Runs stage: ${p}`),
        outputs: info.outputs || ['Streaming execution timeline and formatted deliverable'],
        tags: info.tags || ['Live SSE'],
        action: isCurrent
          ? { label: 'Run Workflow', fn: () => { closeInspector(); startWfStream(); } }
          : { label: 'Jump to Studio', fn: () => { selectWf(k, false); switchView('studio'); } }
      });
    }
    function inspectGraph(name, path) {
      const wf = GRAPH_TO_WF[name];
      const info = wf ? WF_INFO[wf] : null;
      openInspector({
        cat: 'Registered Execution Graph',
        title: name,
        badge: wf ? 'Launchable' : 'Sub-workflow',
        badgeCls: wf ? 'ok' : '',
        summary: info?.summary || 'Internal building-block graph used by higher-level supervisor workflows.',
        steps: info?.steps || ['Defined in langgraph.json.', `Source module: ${path}`],
        outputs: info?.outputs || ['Structured state updates passed to parent graph'],
        tags: [path],
        action: wf ? { label: 'Launch in Studio', fn: () => { selectWf(wf); switchView('studio'); } } : null
      });
    }
    function inspectAgent(kind, idx) {
      const a = (CACHED_AGENTS[kind] || [])[idx];
      if (!a) return;
      openInspector({
        cat: kind === 'custom' ? 'Custom Agent' : 'Built-in Agent',
        title: a.name,
        badge: kind === 'custom' ? (a.visibility || 'workspace') : (a.category || 'ready-made'),
        badgeCls: kind === 'custom' ? 'violet' : 'ok',
        summary: a.purpose || 'Executes workspace tasks inside Mission Engine.',
        steps: [
          a.instructions ? `Follows instructions: ${a.instructions.slice(0, 140)}` : 'Runs its built-in workflow instructions and safety guardrails.',
          `Uses model policy: ${a.model_policy || 'auto'}.`,
          `Human approval gate: ${a.require_approval ? 'Enabled' : 'Optional'}.`
        ],
        outputs: ['Structured deliverable tailored to your objective'],
        tags: a.tools && a.tools.length ? a.tools : ['Workspace Context'],
        action: { label: 'Use in Mission Engine', fn: () => useAgent(a.id) }
      });
    }
    function inspectDoc(idx) {
      const d = CACHED_DOCS[idx];
      if (!d) return;
      openInspector({
        cat: 'Indexed Document',
        title: d.title,
        badge: d.source_type || 'document',
        badgeCls: 'ok',
        summary: `Stored strictly inside the active workspace (${ACTIVE_WS}) and split into ${d.chunk_count} searchable chunks.`,
        steps: ['Agents match user queries against these chunks.', 'Relevant text is cited directly inside answers.', 'Removing this doc immediately drops it from search.'],
        outputs: [`${d.chunk_count} indexed chunks`, `Indexed at ${d.indexed_at}`],
        tags: ['Tenant Isolated', 'Cited in RAG']
      });
    }
    function inspectIntegration(idx) {
      const i = CACHED_INTS[idx];
      if (!i) return;
      const connected = i.status === 'connected';
      openInspector({
        cat: 'Tool Integration',
        title: i.name,
        badge: i.status,
        badgeCls: connected ? 'ok' : 'err',
        summary: connected
          ? 'Authorized for agents in this workspace. Revoking it immediately blocks tool calls with HTTP 403.'
          : 'Currently revoked. Agents and API endpoints cannot use this tool until reconnected.',
        steps: [`Category: ${i.category || 'tool'}`, `Scopes: ${(i.scopes || []).join(', ') || 'standard'}`, 'Changes take effect immediately and are logged in Audit Log.'],
        outputs: ['Live access control per workspace'],
        tags: i.scopes || [],
        action: { label: connected ? 'Revoke Access' : 'Reconnect Tool', fn: async () => { await toggleInt(i.key, connected ? 'revoked' : 'connected'); closeInspector(); } }
      });
    }
    function inspectMemory(k) { const m = MEM_INFO[k]; if (m) openInspector(m); }
    function inspectOpportunity(key) {
      const info = OPP_INFO[key];
      const o = (CACHED_P3?.opportunities || []).find(x => x.key === key);
      if (!info) return;
      openInspector({
        cat: 'Flagship Candidate',
        title: info.title,
        badge: o?.weighted_total != null ? `${o.weighted_total}% score` : 'Not scored yet',
        badgeCls: o?.weighted_total != null ? 'violet' : 'warn',
        summary: info.summary,
        steps: info.steps,
        outputs: info.outputs,
        tags: ['Score 1–5 from Interviews', 'Weighted 100%']
      });
    }
    function inspectSegment(key) {
      const seg = (CACHED_P3?.segments || []).find(s => s.key === key);
      if (!seg) return;
      openInspector({
        cat: 'Discovery Segment',
        title: seg.label,
        badge: `${seg.count} / ${seg.target}`,
        badgeCls: seg.count >= seg.target ? 'ok' : 'warn',
        summary: 'Target 5 real discovery interviews in this segment so conclusions are not biased toward one buyer type.',
        steps: ['Ask about recent real workflows before showing KRICHVORA.', 'Obtain consent before logging interview notes.'],
        outputs: ['Balanced segment coverage']
      });
    }

    function renderOverviewTools() {
      document.getElementById('overview-tools-grid').innerHTML = OVERVIEW_TOOLS.map(t => `
        <div class="tool-card inspectable" tabindex="0" onclick="inspectKey('${t.key}')">
          <div class="tool-card-top">
            <h4>${esc(t.title)}</h4>
            <span class="badge ${t.cls}">${esc(t.badge)}</span>
          </div>
          <p>${esc(t.desc)}</p>
          <div class="tool-card-foot">
            <span style="color:var(--text-muted);">Click to explain</span>
            <span class="insp-cue">Details →</span>
          </div>
        </div>`).join('');
    }

    /* ---- Parallax & Scroll Engine ---- */
    const REDUCED_MOTION = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function syncTopbarHeight() {
      const tb = document.getElementById('topbar');
      if (tb) document.documentElement.style.setProperty('--topbar-h', `${Math.ceil(tb.getBoundingClientRect().height)}px`);
    }
    let pxTicking = false;
    function setActiveTab(name) {
      if (!name) return;
      ACTIVE_SECTION = name;
      document.querySelectorAll('.vtab').forEach(t => {
        const isOn = t.dataset.view === name;
        t.classList.toggle('active', isOn);
        if (isOn) {
          const nav = t.parentElement;
          if (nav && nav.scrollWidth > nav.clientWidth) {
            const left = t.offsetLeft - 24;
            const right = t.offsetLeft + t.offsetWidth + 24;
            if (left < nav.scrollLeft) nav.scrollLeft = left;
            else if (right > nav.scrollLeft + nav.clientWidth) nav.scrollLeft = right - nav.clientWidth;
          }
        }
      });
    }
    function updateScrollSpy() {
      const sections = Array.from(document.querySelectorAll('main > section.view'));
      if (!sections.length) return;
      const topbarH = document.getElementById('topbar')?.getBoundingClientRect().height || 92;
      const probeY = topbarH + 140;
      let current = sections[0].id.replace('view-', '');
      for (const sec of sections) {
        const r = sec.getBoundingClientRect();
        if (r.top <= probeY) current = sec.id.replace('view-', '');
      }
      if ((window.innerHeight + window.scrollY) >= (document.documentElement.scrollHeight - 24)) {
        current = sections[sections.length - 1].id.replace('view-', '');
      }
      if (current !== ACTIVE_SECTION) setActiveTab(current);
    }
    function updateParallax() {
      pxTicking = false;
      const y = window.scrollY || window.pageYOffset || 0;
      const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const bar = document.getElementById('scroll-progress-bar');
      if (bar) bar.style.transform = `scaleX(${Math.min(1, Math.max(0, y / maxScroll)).toFixed(4)})`;
      updateScrollSpy();
      if (REDUCED_MOTION) return;

      const pct = Math.min(1, Math.max(0, y / maxScroll));
      document.querySelectorAll('[data-px-bg]').forEach(el => {
        const sp = parseFloat(el.getAttribute('data-px-bg')) || 0;
        const drift = -(pct * 900 * sp);
        el.style.transform = `translate3d(0, ${drift.toFixed(1)}px, 0)`;
      });
      const vhHalf = window.innerHeight / 2;
      document.querySelectorAll('.view [data-parallax]').forEach(el => {
        const sp = parseFloat(el.getAttribute('data-parallax')) || 0;
        const rot = parseFloat(el.getAttribute('data-parallax-rot')) || 0;
        if (el.classList.contains('hero-orbit')) {
          const dy = Math.max(-90, Math.min(90, y * sp));
          const deg = -14 + Math.max(-10, Math.min(10, y * rot));
          el.style.transform = `translate3d(-50%, calc(-46% + ${dy.toFixed(1)}px), 0) rotate(${deg.toFixed(2)}deg)`;
        } else if (el.closest('#view-overview .hero-banner')) {
          const dy = Math.max(-54, Math.min(54, y * sp));
          el.style.transform = `translate3d(0, ${dy.toFixed(1)}px, 0)`;
        } else {
          const rect = el.getBoundingClientRect();
          const dist = (rect.top + rect.height / 2) - vhHalf;
          const dy = Math.max(-36, Math.min(36, dist * sp));
          el.style.transform = `translate3d(0, ${dy.toFixed(1)}px, 0)`;
        }
      });
    }
    function toggleSidebar() {
      const sb = document.getElementById('app-sidebar');
      const bd = document.getElementById('sidebar-backdrop');
      const willOpen = !sb.classList.contains('open');
      sb.classList.toggle('open', willOpen);
      bd.classList.toggle('open', willOpen);
      document.body.classList.toggle('sidebar-open', willOpen);
      document.getElementById('sidebar-toggle-btn')?.setAttribute('aria-expanded', String(willOpen));
    }
    function closeSidebar() {
      document.getElementById('app-sidebar')?.classList.remove('open');
      document.getElementById('sidebar-backdrop')?.classList.remove('open');
      document.body.classList.remove('sidebar-open');
      document.getElementById('sidebar-toggle-btn')?.setAttribute('aria-expanded', 'false');
    }
    document.getElementById('sidebar-close-btn')?.addEventListener('click', (e) => {
      e.preventDefault();
      closeSidebar();
    });
    function parseHashView() {
      const raw = (window.location.hash || '').replace(/^#\/?/, '').trim();
      const valid = ['overview', 'missions', 'studio', 'agents', 'knowledge', 'memory', 'validation', 'control', 'brand'];
      return valid.includes(raw) ? raw : 'overview';
    }
    function updateScrollSpy() { /* Disabled: each view is now its own dedicated screen. */ }
    function updateParallax() { pxTicking = false; }
    function scheduleParallax() {}
    function setupRevealObserver() { document.querySelectorAll('.reveal.pre').forEach(el => el.classList.remove('pre')); }

    window.addEventListener('resize', () => { syncTopbarHeight(); if (window.innerWidth > 820) closeSidebar(); });
    window.addEventListener('hashchange', () => {
      if (!CURRENT_USER) return;
      const next = parseHashView();
      if (next !== ACTIVE_SECTION) switchView(next);
    });
    document.addEventListener('click', (e) => {
      if (!e.target.closest('.user-menu-wrap')) {
        document.getElementById('user-popover')?.classList.remove('open');
        document.getElementById('auth-btn')?.setAttribute('aria-expanded', 'false');
      }
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        closeConfirm();
        document.getElementById('user-popover')?.classList.remove('open');
        closeInspector();
        closeModals();
        closeSidebar();
      }
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
        const id = document.activeElement?.id;
        if (['wf-prompt', 'em-body', 'em-subject', 'em-author'].includes(id)) { e.preventDefault(); startWfStream(); }
        if (id === 'msn-obj') { e.preventDefault(); runMission(); }
      }
    });

    /* ---- Markdown Renderer ---- */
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
        if (/^(?:-{3,}|\*{3,}|_{3,})$/.test(line)) { closeList(); html += '<hr class="md-hr" />'; continue; }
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

    /* ---- Dedicated Separate-View Navigation (Hash-Routed) ---- */
    function switchView(name) {
      const valid = ['overview', 'missions', 'studio', 'agents', 'knowledge', 'memory', 'validation', 'control', 'brand'];
      const targetName = valid.includes(name) ? name : 'overview';
      setActiveTab(targetName);
      document.querySelectorAll('main > section.view').forEach(sec => {
        sec.classList.toggle('active', sec.id === `view-${targetName}`);
      });
      closeInspector();
      closeSidebar();
      document.getElementById('user-popover')?.classList.remove('open');
      if (window.location.hash !== `#${targetName}`) history.replaceState(null, '', `#${targetName}`);
      window.scrollTo({ top: 0, behavior: 'auto' });
      if (targetName === 'missions') loadMissions();
      if (targetName === 'studio') refreshThreads();
      if (targetName === 'agents') loadAgents();
      if (targetName === 'knowledge') loadKnowledge();
      if (targetName === 'memory') loadMemory();
      if (targetName === 'validation') loadValidation();
      if (targetName === 'control') loadControlCenter();
    }

    function openWsModal() { document.getElementById('ws-modal').classList.add('open'); }
    function openAuthModal() { document.getElementById('auth-modal').classList.add('open'); }
    function closeModals() { document.querySelectorAll('.modal-bg').forEach(m => m.classList.remove('open')); }

    function labelForms(root = document) {
      root.querySelectorAll('input, textarea, select').forEach(el => {
        if (el.getAttribute('aria-label') || el.closest('label')) return;
        if (el.id && document.querySelector(`label[for="${CSS.escape(el.id)}"]`)) return;
        const prev = el.previousElementSibling;
        if (prev && prev.tagName === 'LABEL') {
          if (el.id) prev.setAttribute('for', el.id);
          else el.setAttribute('aria-label', prev.textContent.trim());
          return;
        }
        const ph = el.getAttribute('placeholder');
        if (ph) el.setAttribute('aria-label', ph);
      });
    }

    const GOOGLE_ERROR_COPY = {
      cancelled: 'Google sign-in was cancelled.',
      invalid_state: 'Your sign-in session expired. Please try again.',
      missing_code: 'Google sign-in could not be completed. Please try again.',
      unverified_email: 'Your Google account email must be verified before signing in.',
      google_failed: 'Sign in with Google failed. Please try again.',
      unavailable: 'Sign in with Google is not configured on this server.',
    };
    async function initGoogleGateState() {
      try {
        const pr = await fetch('/api/auth/providers');
        if (pr.ok) {
          const pd = await pr.json();
          const wrap = document.getElementById('gate-google-wrap');
          if (wrap) wrap.style.display = pd?.google?.enabled ? 'block' : 'none';
        }
      } catch {}
    }
    function showGoogleLinkCard(info) {
      document.getElementById('gate-form').style.display = 'none';
      document.getElementById('gate-google-wrap').style.display = 'none';
      document.getElementById('gate-title').textContent = 'Link Google account';
      document.getElementById('gate-sub').textContent = 'Confirm your password before connecting sign-in methods.';
      document.getElementById('gate-link-copy').textContent = `An account for ${info.email} already exists. Enter your existing password to link Sign in with Google, or cancel.`;
      document.getElementById('gate-link-form').style.display = 'block';
      document.getElementById('gate-link-pw').value = '';
      document.getElementById('gate-link-pw').focus();
    }
    function hideGoogleLinkCard() {
      document.getElementById('gate-link-form').style.display = 'none';
      document.getElementById('gate-form').style.display = 'block';
      setGateMode('login');
      initGoogleGateState();
    }
    async function submitGoogleLinkConfirm(ev) {
      ev.preventDefault();
      const pw = document.getElementById('gate-link-pw').value;
      if (!pw) { setGateAlert('err', 'Please enter your existing password.'); return; }
      const btn = document.getElementById('gate-link-submit');
      btn.disabled = true; btn.textContent = 'Linking…';
      setGateAlert('', '');
      try {
        const resp = await fetch('/api/auth/google/link-confirm', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ password: pw }),
        });
        const data = await resp.json().catch(() => ({}));
        if (!resp.ok) throw new Error(data.error || 'Could not link account.');
        AUTH_TOKEN = data.token; ACTIVE_WS = data.active_workspace_id || '';
        CURRENT_USER = data.user || null;
        localStorage.setItem('kv_token', AUTH_TOKEN);
        if (ACTIVE_WS) localStorage.setItem('kv_ws', ACTIVE_WS);
        hideGoogleLinkCard();
        await bootstrap();
        toast('Google account linked and signed in.');
      } catch (e) { setGateAlert('err', e.message); }
      finally { btn.disabled = false; btn.textContent = 'Link & sign in'; }
    }
    async function cancelGoogleLink() {
      try { await fetch('/api/auth/google/link-cancel', { method: 'POST' }); } catch {}
      hideGoogleLinkCard();
      setGateAlert('warn', 'Google account linking cancelled.');
    }

    async function bootstrap() {
      renderOverviewTools();
      labelForms();
      syncTopbarHeight();
      const qs = new URLSearchParams(window.location.search);
      const authParam = qs.get('auth');
      const authErr = qs.get('auth_error');
      if (authParam || authErr) {
        history.replaceState(null, '', window.location.pathname + window.location.hash);
      }
      if (authParam === 'google') {
        try {
          const ex = await fetch('/api/auth/google/exchange', { method: 'POST' });
          const exData = await ex.json().catch(() => ({}));
          if (ex.ok && exData.token) {
            AUTH_TOKEN = exData.token; ACTIVE_WS = exData.active_workspace_id || '';
            CURRENT_USER = exData.user || null;
            localStorage.setItem('kv_token', AUTH_TOKEN);
            if (ACTIVE_WS) localStorage.setItem('kv_ws', ACTIVE_WS);
          } else {
            document.body.classList.add('auth-locked');
            await initGoogleGateState();
            setGateAlert('err', exData.error || 'Sign in with Google failed.');
            return;
          }
        } catch {
          document.body.classList.add('auth-locked');
          await initGoogleGateState();
          setGateAlert('err', 'Sign in with Google failed.');
          return;
        }
      } else if (authParam === 'link_required') {
        document.body.classList.add('auth-locked');
        try {
          const lr = await fetch('/api/auth/google/pending-link');
          const ld = await lr.json().catch(() => ({}));
          if (ld && ld.pending) { showGoogleLinkCard(ld); return; }
        } catch {}
        await initGoogleGateState();
        setGateAlert('warn', 'Link request expired. Please try Sign in with Google again.');
        return;
      } else if (authErr) {
        document.body.classList.add('auth-locked');
        await initGoogleGateState();
        setGateAlert('err', GOOGLE_ERROR_COPY[authErr] || 'Sign in with Google failed.');
        return;
      }
      if (!AUTH_TOKEN) {
        document.body.classList.add('auth-locked');
        await initGoogleGateState();
        return;
      }
      let wsData;
      try {
        wsData = await api('/api/workspaces');
      } catch (e) {
        lockToAccessGate('', 'warn');
        return;
      }
      if (!wsData.authenticated || !wsData.user) {
        lockToAccessGate('', 'warn');
        return;
      }
      CURRENT_USER = wsData.user;
      WORKSPACES = wsData.workspaces || [];
      if (!ACTIVE_WS || !WORKSPACES.some(w => w.id === ACTIVE_WS)) {
        ACTIVE_WS = WORKSPACES[0]?.id || '';
        localStorage.setItem('kv_ws', ACTIVE_WS);
      }
      document.body.classList.remove('auth-locked');
      renderWorkspaceSelector();
      document.getElementById('auth-btn').textContent = `${CURRENT_USER.name || CURRENT_USER.email} ▾`;
      document.getElementById('user-pop-name').textContent = CURRENT_USER.name || 'Account';
      document.getElementById('user-pop-email').textContent = CURRENT_USER.email || '';

      try {
        const status = await api('/api/status');
        WORKFLOWS = status.workflows || {};
        const prov = status.provider || {};
        document.getElementById('ov-model').textContent = `${prov.provider || 'auto'} · ${prov.model || 'ready'}`;
        document.getElementById('ov-runtime-badges').innerHTML =
          `<span class="badge ${prov.provider==='unconfigured'?'warn':'ok'} inspectable" onclick="inspectKey('cc_policy')"><span class="dot pulse"></span> Model · ${esc(prov.model || 'ready')}</span>` +
          `<span class="badge inspectable" onclick="inspectKey('tool_search')">Retrieval · ${esc(prov.search_backend || 'free')}</span>` +
          `<span class="badge violet inspectable" onclick="inspectKey('platform_overview')">Open Tool Guide (?)</span>`;
        renderTeamRail();
        renderGraphRegistry(status.graphs || {});
      } catch (e) {
        document.getElementById('ov-runtime-badges').innerHTML = `<span class="badge warn">Runtime status unavailable</span>`;
      }
      await refreshAll();
      syncTopbarHeight();
      switchView(parseHashView());
    }

    function renderWorkspaceSelector() {
      const sel = document.getElementById('ws-select');
      sel.innerHTML = WORKSPACES.map(w => `<option value="${esc(w.id)}" ${w.id===ACTIVE_WS?'selected':''}>${esc(w.name)}</option>`).join('');
      const cur = WORKSPACES.find(w => w.id === ACTIVE_WS);
      const role = cur ? cur.my_role : 'member';
      document.getElementById('role-badge').textContent = role;
      const popRole = document.getElementById('user-pop-role');
      if (popRole) popRole.textContent = role;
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
      await Promise.allSettled([loadAgents(), loadMissions(), loadKnowledge(), loadMemory(), loadValidation(), loadControlCenter(), refreshThreads()]);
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

    /* ---- Mission Engine ---- */
    function launchQuickMission() {
      const val = document.getElementById('quick-mission-input').value.trim();
      if (val) document.getElementById('msn-obj').value = val;
      switchView('missions');
      runMission();
    }
    async function exportMission(fmt) {
      if (!ACTIVE_MISSION_ID) return;
      try {
        await downloadAuthed(`/api/missions/${encodeURIComponent(ACTIVE_MISSION_ID)}/export?format=${encodeURIComponent(fmt)}`, `krichvora-mission-${ACTIVE_MISSION_ID}.${fmt}`);
        toast(`Mission exported (.${fmt}).`);
      } catch (e) { toast(e.message); }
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
        if (resp.status === 401) { lockToAccessGate('Your session expired. Please sign in again.', 'warn'); return; }
        if (!resp.ok) { const d = await resp.json().catch(() => ({})); throw new Error(d.error || 'Could not start mission.'); }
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
      document.getElementById('msn-run-btn').disabled = false;
      loadMissions();
      scheduleParallax();
    }
    function renderMissionStep(s) {
      const box = document.getElementById('msn-steps');
      const div = document.createElement('div');
      div.className = `step-card ${s.status} inspectable`;
      div.onclick = () => inspectStage(s.stage_num);
      div.innerHTML = `<div class="step-head"><span>${s.stage_num}. ${esc(s.stage)}</span><span>${s.elapsed_ms} ms</span></div><div class="step-body">${esc(s.detail)}</div>`;
      box.appendChild(div);
    }
    function renderMissionDeliverable(text, sources, verification) {
      document.getElementById('msn-output').innerHTML = renderMarkdown(text || '') || 'No content.';
      document.getElementById('msn-verify').innerHTML = (verification && typeof verification.score === 'number')
        ? `<span class="badge ${verification.passed?'ok':'warn'}">Verification ${Math.round(verification.score*100)}%</span>` +
          (verification.checks || []).map(c => `<span class="badge ${c.passed?'ok':'warn'}">${esc(c.check)}: ${c.passed?'Pass':'Review'}</span>`).join('')
        : '';
      document.getElementById('msn-sources').innerHTML = (sources && sources.length)
        ? `<div class="eyebrow">Sources (${sources.length})</div>` + sources.map((s, i) => `<div class="list-item"><div><strong>[${i+1}] ${esc(s.title)}</strong><div class="meta">${esc(s.type)} ${s.url ? '· ' + esc(s.url) : ''}</div></div></div>`).join('')
        : '';
    }
    function showExports(mid) {
      if (!mid) return;
      ACTIVE_MISSION_ID = mid;
      document.getElementById('msn-exports').style.display = 'flex';
    }
    async function decideMission(decision) {
      if (!ACTIVE_MISSION_ID) return;
      try {
        const u = await api(`/api/missions/${ACTIVE_MISSION_ID}/decision`, { method: 'POST', body: JSON.stringify({ decision, note: document.getElementById('msn-approval-note').value }) });
        document.getElementById('msn-approval-box').classList.remove('visible');
        document.getElementById('msn-status').textContent = u.status;
        document.getElementById('msn-status').className = `badge ${u.status==='completed'?'ok':'err'}`;
        document.getElementById('msn-steps').innerHTML = ''; (u.steps || []).forEach(renderMissionStep);
        renderMissionDeliverable(u.output_text, u.sources, u.verification);
        toast(`Mission ${u.status}.`); loadMissions();
      } catch (e) { toast(e.message); }
    }
    async function loadMissions() {
      try {
        const d = await api('/api/missions');
        document.getElementById('msn-history').innerHTML = d.missions.length
          ? d.missions.map(m => `<div class="list-item inspectable" onclick="openMission('${esc(m.id)}')"><div><strong>${esc(m.title)}</strong><div class="meta">${esc(m.agent_name)} · ${esc(m.model)} · ~${m.est_tokens} tok · ${esc(m.created_at)}</div></div><div class="row"><span class="badge ${m.status==='completed'?'ok':(m.status==='awaiting_approval'?'warn':'err')}">${esc(m.status)}</span><button class="btn btn-outline btn-sm" onclick="event.stopPropagation();openMission('${esc(m.id)}')">Inspect</button></div></div>`).join('')
          : '<p>No missions executed in this workspace yet.</p>';
      } catch {}
    }
    async function openMission(mid) {
      try {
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
      } catch (e) { toast(e.message); }
    }

    /* ---- Workforce Studio ---- */
    function renderTeamRail() {
      document.getElementById('team-rail').innerHTML = Object.entries(WORKFLOWS).map(([k, m]) => `
        <button class="rail-item ${k===ACTIVE_WF?'active':''}" data-wf="${esc(k)}" onclick="selectWf('${esc(k)}', true)">
          <div class="rail-top"><span class="rail-num">${esc(m.index || '•')}</span><span class="rail-tag">${esc(m.tag || m.kind)}</span></div>
          <div class="rail-name">${esc(m.short_label || m.label)}</div>
        </button>`).join('');
      selectWf(ACTIVE_WF, false);
    }
    function renderStepper(wf, activeNode = '', status = '') {
      const meta = WORKFLOWS[wf] || {};
      const stages = meta.pipeline || [], keys = meta.pipeline_keys || [];
      document.getElementById('stepper').innerHTML = stages.map((lbl, i) => {
        const key = (keys[i] || lbl).toLowerCase();
        const nlc = (activeNode || '').toLowerCase();
        let cls = 'step-stage';
        if (nlc && (nlc.includes(key) || key.includes(nlc.split('_')[0]))) cls += status === 'paused' ? ' paused' : (status === 'running' ? ' active' : ' done');
        return `<div class="${cls}" onclick="inspectWorkflow('${esc(wf)}')"><span class="s-dot">${String(i+1).padStart(2,'0')}</span><span>${esc(lbl)}</span></div>` + (i < stages.length - 1 ? `<div class="step-line"></div>` : '');
      }).join('');
    }
    function selectWf(k, showGuide = false) {
      const changed = k !== ACTIVE_WF;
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
      if (changed) clearStudio();
      document.getElementById('wf-hitl').classList.remove('visible');
      if (showGuide) inspectWorkflow(k);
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
      document.getElementById('wf-output').innerHTML = WF_RAW_TEXT ? renderMarkdown(WF_RAW_TEXT) : 'Ready to execute. Pick a team and click Run Workflow.';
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
      tl.innerHTML = '<div class="timeline-empty">Routing decisions, handoffs, tool calls, and memory updates appear here as the team runs.</div>';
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
        ? `<pre class="step-detail">${esc(shortDet)}</pre><details class="step-details-toggle" onclick="event.stopPropagation()"><summary>Show full detail</summary><pre class="step-detail" style="margin-top:4px;">${esc(det)}</pre></details>`
        : `<pre class="step-detail">${esc(det)}</pre>`;
      const div = document.createElement('div');
      div.className = `step-item kind-${s.kind || 'agent'} inspectable`;
      div.onclick = () => openInspector({ cat: 'Execution Step', title: s.title || 'Agent Step', badge: s.agent_role || 'agent', badgeCls: 'violet', summary: det || 'Completed workflow node.', tags: [`${s.elapsed_ms||0} ms`, s.kind || 'step'] });
      div.innerHTML = `<div class="step-top"><span>${esc(s.title)}</span><span class="session-meta">${s.elapsed_ms||0} ms</span></div><div class="step-role">${esc(s.agent_role)}</div>${detHtml}`;
      tl.appendChild(div);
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
      document.getElementById('wf-badge').className = 'badge violet';
      document.getElementById('wf-badge').innerHTML = '<span class="dot pulse"></span> Running…';
      try {
        const resp = await fetch(url, { method: 'POST', headers: apiHeaders(), body: JSON.stringify(body) });
        if (resp.status === 401) { lockToAccessGate('Your session expired. Please sign in again.', 'warn'); return; }
        if (!resp.ok) { const d = await resp.json().catch(() => ({})); throw new Error(d.error || 'Workflow request failed.'); }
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
      selectWf(t.workflow, false);
      ACTIVE_WF_THREAD = t.thread_id; document.getElementById('wf-thread-lbl').textContent = tid;
      WF_STEP_COUNT = 0; document.getElementById('wf-steps').innerHTML = ''; (t.steps || []).forEach(appendWfStep);
      setWfOutput(t.final_output || '');
    }

    /* ---- Agents & 10-Graph Registry ---- */
    let CACHED_GRAPHS = [];
    function renderGraphRegistry(graphs) {
      CACHED_GRAPHS = Object.entries(graphs);
      document.getElementById('graph-list').innerHTML = CACHED_GRAPHS.map(([name, path], i) => {
        const wf = GRAPH_TO_WF[name];
        const act = wf ? `<button class="btn btn-outline btn-sm" onclick="event.stopPropagation();selectWf('${wf}',false);switchView('studio')">Launch</button>` : `<span style="font-size:11px;color:var(--text-muted);">Sub-workflow</span>`;
        return `<div class="index-row inspectable" onclick="inspectGraphByIdx(${i})"><div class="index-num">${String(i+1).padStart(2,'0')}</div><div><div class="index-name">${esc(name)}</div><div class="index-path">${esc(path).replace(/\//g,'/<wbr>')}</div></div><div>${act}</div></div>`;
      }).join('');
    }
    function inspectGraphByIdx(i) { const g = CACHED_GRAPHS[i]; if (g) inspectGraph(g[0], g[1]); }

    async function loadAgents() {
      try {
        const data = await api('/api/agents');
        CACHED_AGENTS = data;
        document.getElementById('msn-agent').innerHTML = `<option value="auto">Auto Coordinator</option>` +
          data.custom.map(a => `<option value="${esc(a.id)}">[Custom] ${esc(a.name)}</option>`).join('') +
          data.builtin.map(a => `<option value="${esc(a.id)}">${esc(a.name)}</option>`).join('');
        document.getElementById('custom-agents-list').innerHTML = data.custom.length
          ? data.custom.map((a, i) => `<div class="list-item inspectable" onclick="inspectAgent('custom',${i})"><div style="min-width:0;flex:1;"><strong>${esc(a.name)}</strong><div class="meta">${esc(a.purpose)} · ${esc(a.visibility)}</div></div><div class="row" style="flex-wrap:nowrap;flex-shrink:0;"><button class="btn btn-outline btn-sm" onclick="event.stopPropagation();useAgent('${esc(a.id)}')">Run</button><button class="btn btn-danger btn-sm" onclick="event.stopPropagation();deleteAgent('${esc(a.id)}')">Delete</button></div></div>`).join('')
          : '<p>No custom agents yet.</p>';
        document.getElementById('builtin-agents-list').innerHTML = data.builtin.map((a, i) => `<div class="list-item inspectable" onclick="inspectAgent('builtin',${i})"><div><strong>${esc(a.name)}</strong><div class="meta">${esc(a.category)} — ${esc(a.purpose)}</div></div><button class="btn btn-outline btn-sm" onclick="event.stopPropagation();useAgent('${esc(a.id)}')">Use</button></div>`).join('');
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
    async function deleteAgent(id) {
      const a = (CACHED_AGENTS.custom || []).find(x => x.id === id);
      requestConfirm('Delete agent?', `“${a?.name || 'This agent'}” will be permanently removed from this workspace.`, 'Delete', async () => {
        try { await api(`/api/agents/${encodeURIComponent(id)}`, { method: 'DELETE' }); await loadAgents(); toast('Agent deleted.'); } catch (e) { if (!e.handled) toast(e.message); }
      });
    }

    /* ---- Knowledge, Search, Papers & Live Feeds ---- */
    function readKbFile(ev) {
      const f = ev.target.files?.[0]; if (!f) return;
      if (!document.getElementById('kb-title').value) document.getElementById('kb-title').value = f.name;
      const r = new FileReader(); r.onload = () => { document.getElementById('kb-content').value = String(r.result || ''); }; r.readAsText(f);
    }
    async function loadKnowledge() {
      try {
        const data = await api('/api/knowledge');
        CACHED_DOCS = data.docs || [];
        document.getElementById('kb-docs-list').innerHTML = CACHED_DOCS.length
          ? CACHED_DOCS.map((d, i) => `<div class="list-item inspectable" onclick="inspectDoc(${i})"><div><strong>${esc(d.title)}</strong><div class="meta">${esc(d.source_type)} · ${d.chunk_count} chunks</div></div><button class="btn btn-danger btn-sm" onclick="event.stopPropagation();deleteDoc('${esc(d.id)}')">Remove</button></div>`).join('')
          : '<p>No documents indexed in this workspace yet.</p>';
      } catch {}
    }
    async function ingestDoc() {
      try {
        await api('/api/knowledge', { method: 'POST', body: JSON.stringify({ title: document.getElementById('kb-title').value, source_type: document.getElementById('kb-type').value, content: document.getElementById('kb-content').value }) });
        document.getElementById('kb-title').value = ''; document.getElementById('kb-content').value = ''; await loadKnowledge(); toast('Document indexed.');
      } catch (e) { toast(e.message); }
    }
    async function deleteDoc(id) {
      const d = CACHED_DOCS.find(x => x.id === id);
      requestConfirm('Remove document?', `“${d?.title || 'This document'}” will be removed from this workspace.`, 'Remove', async () => {
        try {
          await api(`/api/knowledge/${encodeURIComponent(id)}`, { method: 'DELETE' });
          await loadKnowledge();
          const sr = document.getElementById('kb-search-results');
          if (sr && sr.innerHTML.trim()) {
            const q = document.getElementById('kb-query')?.value?.trim();
            if (q) await searchKb(); else sr.innerHTML = '';
          }
          toast('Document removed.');
        } catch (e) { if (!e.handled) toast(e.message); }
      });
    }
    async function searchKb() {
      try {
        const data = await api('/api/knowledge/search', { method: 'POST', body: JSON.stringify({ query: document.getElementById('kb-query').value }) });
        document.getElementById('kb-search-results').innerHTML = data.results.length
          ? data.results.map(r => `<div class="list-item"><div><strong>${esc(r.citation)} (score ${r.score})</strong><div class="meta">${esc(r.text.slice(0,240))}</div></div></div>`).join('')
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
    async function loadStarterPack(pack) {
      try {
        const r = await api('/api/knowledge/load-pack', { method: 'POST', body: JSON.stringify({ pack }) });
        await loadKnowledge();
        try { const a = await api('/api/analytics'); document.getElementById('ov-docs').textContent = a.knowledge_docs; } catch {}
        toast(`Pack '${pack}': added ${r.added_count}, skipped ${r.skipped_count}.`);
      } catch (e) { toast(e.message); }
    }
    async function searchPapers() {
      const box = document.getElementById('paper-results'); box.innerHTML = '<p>Searching arXiv &amp; OpenAlex…</p>';
      try {
        const r = await api('/api/research/papers', { method: 'POST', body: JSON.stringify({ query: document.getElementById('paper-q').value, source: document.getElementById('paper-src').value }) });
        LAST_PAPERS = r.results || [];
        box.innerHTML = LAST_PAPERS.length
          ? LAST_PAPERS.map((p, idx) => `<div class="list-item"><div><a href="${esc(p.url)}" target="_blank" rel="noopener" style="color:var(--silver-light);font-weight:600;text-decoration:none;">${esc(p.title)}</a><div class="meta"><span class="badge violet" style="margin-right:6px;">${esc(p.source)}</span>${esc(p.year || '')} ${(p.authors||[]).length ? '· ' + esc(p.authors.join(', ')) : ''}<br/>${esc(p.snippet || '')}</div></div><button class="btn btn-outline btn-sm" onclick="savePaperToKb(${idx})">Save to KB</button></div>`).join('')
          : '<p>No papers found.</p>';
      } catch (e) { box.innerHTML = `<p>${esc(e.message)}</p>`; }
    }
    async function savePaperToKb(idx) {
      const p = LAST_PAPERS[idx]; if (!p) return;
      try {
        const content = `# ${p.title}\n\nSource: ${p.source} (${p.year || 'n.d.'})\nAuthors: ${(p.authors||[]).join(', ')}\nURL: ${p.url}\n\n## Summary\n${p.snippet || ''}`;
        await api('/api/knowledge', { method: 'POST', body: JSON.stringify({ title: `${p.source.toUpperCase()}: ${p.title}`, source_type: 'research', content }) });
        await loadKnowledge(); toast('Paper saved to Knowledge Base.');
      } catch (e) { toast(e.message); }
    }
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
    function quickLive(src, q) { document.getElementById('live-src').value = src; document.getElementById('live-q').value = q; setLivePlaceholder(); fetchLiveData(); }
    async function fetchLiveData() {
      const box = document.getElementById('live-results'); box.innerHTML = '<p>Fetching live public data…</p>';
      try {
        const r = await api('/api/research/live', { method: 'POST', body: JSON.stringify({ source: document.getElementById('live-src').value, query: document.getElementById('live-q').value }) });
        LAST_LIVE = r.results || [];
        box.innerHTML = LAST_LIVE.length
          ? LAST_LIVE.map((item, idx) => `<div class="list-item"><div><a href="${esc(item.url)}" target="_blank" rel="noopener" style="color:var(--silver-light);font-weight:600;text-decoration:none;">${esc(item.title)}</a><div class="meta"><span class="badge violet" style="margin-right:6px;">${esc(item.source)}</span>${esc(item.meta || '')}<br/>${esc(item.snippet || '')}</div></div><button class="btn btn-outline btn-sm" onclick="saveLiveToKb(${idx})">Save to KB</button></div>`).join('')
          : '<p>No items returned.</p>';
      } catch (e) { box.innerHTML = `<p>${esc(e.message)}</p>`; }
    }
    async function saveLiveToKb(idx) {
      const item = LAST_LIVE[idx]; if (!item) return;
      try {
        const content = `# ${item.title}\n\nSource: ${item.meta || item.source}\nURL: ${item.url}\n\n${item.snippet || ''}`;
        await api('/api/knowledge', { method: 'POST', body: JSON.stringify({ title: `${item.source.toUpperCase()}: ${item.title}`, source_type: 'live_data', content }) });
        await loadKnowledge(); toast('Saved live item to Knowledge Base.');
      } catch (e) { toast(e.message); }
    }

    /* ---- Persistent Memory ---- */
    async function loadMemory() {
      try {
        const r = await api('/api/memory');
        document.getElementById('mem-raw').textContent = JSON.stringify(r, null, 2);
        const emailHtml = (r.email_memories || []).length ? r.email_memories.slice().reverse().map(m => `<div class="mem-entry">${esc(m)}</div>`).join('') : '<div class="mem-entry">No inbox notes recorded yet.</div>';
        const musicHtml = (r.music_profiles || []).length ? r.music_profiles.map(p => { const mem = (p.value && p.value.memory) || p.value || {}; const prefs = Array.isArray(mem.music_preferences) ? mem.music_preferences.join(', ') : JSON.stringify(mem); return `<div class="mem-entry"><strong>Customer #${esc(mem.customer_id || p.namespace?.[1] || '?')}</strong><br/>${esc(prefs)}</div>`; }).join('') : '<div class="mem-entry">Run Customer Operations to store a profile.</div>';
        const deepHtml = (r.deep_agent_memories || []).length ? r.deep_agent_memories.map(d => `<div class="mem-entry"><strong>${esc(d.key)}</strong><br/>${esc(JSON.stringify(d.value).slice(0,140))}</div>`).join('') : '<div class="mem-entry">Approve a Strategy &amp; Content write to store notes.</div>';
        document.getElementById('mem-cards').innerHTML =
          `<div class="mem-col inspectable" onclick="inspectMemory('inbox')"><h4>Executive Inbox Notes <span class="insp-cue">→</span></h4>${emailHtml}</div>` +
          `<div class="mem-col inspectable" onclick="inspectMemory('customer')"><h4>Customer Profiles <span class="insp-cue">→</span></h4>${musicHtml}</div>` +
          `<div class="mem-col inspectable" onclick="inspectMemory('strategy')"><h4>Strategy Context Store <span class="insp-cue">→</span></h4>${deepHtml}</div>`;
      } catch {}
    }
    function toggleMemRaw() { const el = document.getElementById('mem-raw'); el.style.display = el.style.display === 'none' ? 'block' : 'none'; }

    /* ---- Control Center (uses Promise.allSettled so member role stays clean!) ---- */
    async function loadControlCenter() {
      const [aR, intsR, memR, audR, evR, wsR] = await Promise.allSettled([
        api('/api/analytics'), api('/api/integrations'), api('/api/members'),
        api('/api/audit'), api('/api/evals/latest'), api('/api/workspaces'),
      ]);
      if (aR.status === 'fulfilled') {
        const a = aR.value;
        document.getElementById('cc-missions').textContent = a.total_missions;
        document.getElementById('cc-failed').textContent = `${a.failed_missions} failed`;
        document.getElementById('cc-tokens').textContent = a.est_tokens;
        document.getElementById('cc-cost').textContent = `$${a.est_cost_usd.toFixed(5)} est. cost`;
        document.getElementById('cc-lat').textContent = `${a.avg_duration_ms} ms`;
        document.getElementById('cc-ints').textContent = `${a.connected_integrations} / ${a.total_integrations}`;
      }
      if (wsR.status === 'fulfilled') {
        const curWs = (wsR.value.workspaces || []).find(w => w.id === ACTIVE_WS);
        if (curWs?.model_policy) {
          document.getElementById('pol-provider').value = curWs.model_policy.primary_provider || 'auto';
          document.getElementById('pol-model').value = curWs.model_policy.primary_model || '';
          document.getElementById('pol-fallback').checked = !!curWs.model_policy.fallback_enabled;
          document.getElementById('pol-appr').checked = !!curWs.model_policy.require_approval_for_external;
        }
      }
      if (intsR.status === 'fulfilled') {
        CACHED_INTS = intsR.value.integrations || [];
        document.getElementById('int-list').innerHTML = CACHED_INTS.map((i, idx) => `<div class="list-item inspectable" onclick="inspectIntegration(${idx})"><div><strong>${esc(i.name)}</strong><div class="meta">${esc(i.category)} · ${esc(i.scopes.join(', '))}</div></div><div class="row"><span class="badge ${i.status==='connected'?'ok':'err'}">${esc(i.status)}</span><button class="btn btn-outline btn-sm" onclick="event.stopPropagation();toggleInt('${esc(i.key)}','${i.status==='connected'?'revoked':'connected'}')">${i.status==='connected'?'Revoke':'Connect'}</button></div></div>`).join('');
      }
      if (memR.status === 'fulfilled') {
        CACHED_MEMBERS = memR.value.members || [];
        document.getElementById('mem-list').innerHTML = CACHED_MEMBERS.map(m => {
          const isSelf = (CURRENT_USER?.email && m.email && m.email.toLowerCase() === CURRENT_USER.email.toLowerCase()) || (CURRENT_USER?.id && m.id === CURRENT_USER.id);
          return `<div class="list-item"><div><strong>${esc(m.name)} ${isSelf ? '<span class="badge" style="margin-left:4px;">You</span>' : ''}</strong><div class="meta">${esc(m.email)}</div></div><div class="row"><span class="badge violet">${esc(m.role)}</span>${isSelf ? '' : `<button class="btn btn-danger btn-sm" onclick="removeMember('${esc(m.id)}')">Remove</button>`}</div></div>`;
        }).join('');
      }
      if (audR.status === 'fulfilled') {
        const logs = audR.value.logs || [];
        document.getElementById('audit-list').innerHTML = logs.length
          ? logs.map(l => `<div class="list-item"><div><strong>${esc(l.action)}</strong><div class="meta">${esc(l.actor)} (${esc(l.role)}) · ${esc(l.resource_type)} ${esc(l.resource_id)} · ${esc(l.created_at)}</div></div></div>`).join('')
          : '<p>No audit events yet.</p>';
      } else {
        document.getElementById('audit-list').innerHTML = '<p>Audit logs require owner, admin, or manager access.</p>';
      }
      if (evR.status === 'fulfilled' && evR.value?.results) {
        document.getElementById('cc-evals').innerHTML = evR.value.results.map(r => `<div class="list-item"><div><strong>${esc(r.id)} · ${esc(r.suite)}</strong><div class="meta">${esc(r.actual || (r.grounded?'Grounded':'Wired'))}</div></div><span class="badge ${r.score===1?'ok':''}">${r.score===null?'Ready':Math.round(r.score*100)+'%'}</span></div>`).join('');
      }
    }
    async function toggleInt(k, s) {
      const exec = async () => {
        try { await api(`/api/integrations/${encodeURIComponent(k)}`, { method: 'PATCH', body: JSON.stringify({ status: s }) }); await loadControlCenter(); toast(`Integration ${s}.`); } catch (e) { if (!e.handled) toast(e.message); }
      };
      if (s === 'revoked') {
        const it = CACHED_INTS.find(x => x.key === k);
        requestConfirm('Revoke integration?', `Agents in this workspace will no longer be able to use ${it?.name || k} until reconnected.`, 'Revoke', exec);
      } else {
        await exec();
      }
    }
    async function saveModelPolicy() { try { await api('/api/workspaces/policy', { method: 'PATCH', body: JSON.stringify({ primary_provider: document.getElementById('pol-provider').value, primary_model: document.getElementById('pol-model').value, fallback_enabled: document.getElementById('pol-fallback').checked, require_approval_for_external: document.getElementById('pol-appr').checked }) }); toast('Model & oversight policy saved.'); } catch (e) { if (!e.handled) toast(e.message); } }
    async function addMember() { try { await api('/api/members', { method: 'POST', body: JSON.stringify({ name: document.getElementById('mem-name').value, email: document.getElementById('mem-email').value, role: document.getElementById('mem-role').value }) }); document.getElementById('mem-name').value=''; document.getElementById('mem-email').value=''; await loadControlCenter(); toast('Member saved.'); } catch (e) { if (!e.handled) toast(e.message); } }
    async function removeMember(id) {
      const m = CACHED_MEMBERS.find(x => x.id === id);
      requestConfirm('Remove member?', `${m?.name || 'This member'} will lose access to this workspace.`, 'Remove', async () => {
        try { await api(`/api/members/${encodeURIComponent(id)}`, { method: 'DELETE' }); await loadControlCenter(); toast('Member removed.'); } catch (e) { if (!e.handled) toast(e.message); }
      });
    }
    async function runEval(dry) { try { toast(dry ? 'Running offline wiring check…' : 'Running live evaluations…'); await api('/api/evals', { method: 'POST', body: JSON.stringify({ dry_run: dry }) }); await loadControlCenter(); await refreshAll(); toast('Evaluations updated.'); } catch (e) { toast(e.message); } }

    /* ---- Phase 3 Market Validation ---- */
    let P3_CRITERIA = [];
    async function loadValidation() {
      try {
        const d = await api('/api/validation');
        CACHED_P3 = d;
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
          `<div class="kpi inspectable" style="padding:12px 14px;" onclick="inspectSegment('${esc(s.key)}')"><div class="kpi-lbl">${esc(s.label)}</div><div class="kpi-val" style="font-size:20px;min-height:26px;">${s.count} / ${s.target}</div></div>`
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
          <div class="list-item inspectable" style="flex-direction:column;" onclick="inspectOpportunity('${esc(o.key)}')">
            <div class="row" style="width:100%;justify-content:space-between;">
              <strong>${esc(o.label)} <span class="insp-cue">→</span></strong>
              <span class="badge ${o.weighted_total!=null?'violet':''}">${o.weighted_total!=null ? o.weighted_total + '%' : 'Unscored'}</span>
            </div>
            <div class="grid-2 opp-scores-grid" style="width:100%;margin-top:6px;gap:6px;" onclick="event.stopPropagation()">
              ${P3_CRITERIA.map(c => `<label style="font-size:11px;color:var(--text-muted);display:flex;justify-content:space-between;align-items:center;gap:6px;">${esc(c.label)} (${Math.round(c.weight*100)}%)<input type="number" min="1" max="5" id="opp-${esc(o.key)}-${esc(c.key)}" value="${o.scores?.[c.key] ?? ''}" placeholder="1-5" style="width:58px;padding:4px 6px;font-size:12px;" /></label>`).join('')}
            </div>
            <input id="opp-note-${esc(o.key)}" value="${esc(o.notes)}" onclick="event.stopPropagation()" placeholder="Evidence notes..." style="margin-top:6px;" />
            <button class="btn btn-outline btn-sm" style="margin-top:6px;" onclick="event.stopPropagation();p3SaveOpp('${esc(o.key)}')">Compute &amp; Save</button>
          </div>`).join('');

        document.getElementById('p3-pilots-list').innerHTML = d.pilots.length
          ? d.pilots.map(p => `<div class="list-item"><div><strong>${esc(p.id)} · ${esc(p.org_participant)}</strong><div class="meta">${esc(p.problem)} · ${esc(p.paid_status)} · ${esc(p.next_action_date || '')}</div></div></div>`).join('')
          : '<p>No pilot commitments logged yet.</p>';

        document.getElementById('p3-checklist').innerHTML = d.checklist.map(c =>
          `<label style="display:flex;gap:8px;align-items:flex-start;padding:7px 0;border-bottom:1px solid var(--border);font-size:12.5px;cursor:pointer;color:var(--text-secondary);"><input type="checkbox" style="width:auto;margin-top:3px;" ${c.completed?'checked':''} onchange="p3ToggleCheck('${esc(c.item_id)}', this.checked)" /><span>${esc(c.label)}</span></label>`
        ).join('');

        document.getElementById('p3-guide-body').innerHTML =
          `<p><strong>Opening:</strong> ${esc(d.guide.opening)}</p>` +
          `<p><strong>Neutral Concept (after workflow discussion):</strong> ${esc(d.guide.neutral_concept)}</p>` +
          `<ol style="padding-left:18px;">${d.guide.questions.map(q => `<li>${esc(q)}</li>`).join('')}</ol>`;
        labelForms(document.getElementById('view-validation'));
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
    async function p3DeleteInterview(id) {
      requestConfirm('Delete interview?', `Interview ${id} will be permanently removed.`, 'Delete', async () => {
        try { await api(`/api/validation/interviews/${encodeURIComponent(id)}`, { method: 'DELETE' }); await loadValidation(); toast('Interview deleted.'); } catch (e) { if (!e.handled) toast(e.message); }
      });
    }
    async function p3SaveHypothesis(hid) { try { await api(`/api/validation/hypotheses/${hid}`, { method: 'PATCH', body: JSON.stringify({ status: document.getElementById(`hyp-st-${hid}`).value, evidence_notes: document.getElementById(`hyp-note-${hid}`).value }) }); await loadValidation(); toast(`${hid} updated.`); } catch (e) { toast(e.message); } }
    async function p3SaveOpp(key) {
      const scores = {};
      P3_CRITERIA.forEach(c => { const v = document.getElementById(`opp-${key}-${c.key}`)?.value; if (v !== '') scores[c.key] = Number(v); });
      try { await api(`/api/validation/opportunities/${key}`, { method: 'PATCH', body: JSON.stringify({ scores, notes: document.getElementById(`opp-note-${key}`).value }) }); await loadValidation(); toast('Opportunity weighted score updated.'); } catch (e) { toast(e.message); }
    }
    async function p3ExportReport(fmt) {
      try {
        await downloadAuthed(`/api/validation/decision-report?format=${encodeURIComponent(fmt)}`, fmt === 'json' ? 'krichvora-phase3-decision-report.json' : 'krichvora-phase3-decision-report.md');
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
__TUBES_SCRIPT__
</body>
</html>
"""

INDEX_HTML = (
    INDEX_HTML
    .replace("__TUBES_CSS__", TUBES_CSS)
    .replace("__TUBES_HTML__", TUBES_HTML)
    .replace("__TUBES_SCRIPT__", TUBES_SCRIPT)
)
