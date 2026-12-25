"""KRICHVORA — AI Workforce Platform (Phase 1 Brand Foundation).

Working product name: KRICHVORA (formal trademark & legal name clearance pending
prior to public commercial launch).

Visual identity:
  - Deep black / charcoal foundation (#07080c, #0e1017, #131620)
  - Metallic silver geometric K symbol and KRICHVORA wordmark
  - Selective violet orbital accent (#8b5cf6 / #7c3aed)
  - Clean, high-contrast neutral typography (Inter)
  - No star element, no removed tagline, no registered symbol, no excessive glow
"""

from __future__ import annotations

import importlib
import json
import os
from pathlib import Path

import uvicorn
from langchain_core.messages import HumanMessage
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, Response, StreamingResponse
from starlette.routing import Route

from runtime import (
    THREADS,
    WORKFLOW_META,
    build_resume_command,
    get_memory_snapshot,
    list_threads,
    stream_workflow,
)
from scripts.run_evals import run_evals
from utils.free_search import search_web_raw
from utils.models import get_active_provider_info
from utils.utils import extract_text

ROOT = Path(__file__).resolve().parent
BRAND_DIR = ROOT / "brand"
LANGGRAPH_JSON = ROOT / "langgraph.json"
EVAL_RESULTS_FILE = ROOT / "eval_results.json"

_ALLOWED_BRAND_FILES = {
    "krichvora-mark-dark.svg": "image/svg+xml",
    "krichvora-mark-light.svg": "image/svg+xml",
    "krichvora-mark-mono.svg": "image/svg+xml",
    "krichvora-wordmark.svg": "image/svg+xml",
    "brand-tokens.json": "application/json",
}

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
      --radius-lg: 16px;
      --radius-md: 10px;
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; color-scheme: dark; }

    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: var(--bg); }
    ::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, 0.28); border-radius: 9999px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(148, 163, 184, 0.45); }

    body {
      margin: 0;
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      color: var(--text);
      background-color: var(--bg);
      -webkit-font-smoothing: antialiased;
      line-height: 1.5;
      overflow-x: hidden;
    }

    @keyframes step-in {
      from { opacity: 0; transform: translateY(6px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse-soft {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }

    /* Metallic Silver Wordmark */
    .wordmark-text {
      font-family: 'Inter', sans-serif;
      font-weight: 600;
      letter-spacing: 0.2em;
      background: linear-gradient(180deg, var(--silver-light) 0%, var(--silver-mid) 52%, var(--silver-dark) 100%);
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      text-transform: uppercase;
      line-height: 1;
    }

    /* Navigation Bar */
    .nav-shell {
      position: fixed; top: 0; left: 0; right: 0; z-index: 50;
      background: rgba(7, 8, 12, 0.78);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
    }
    .nav-inner {
      max-width: 1280px; margin: 0 auto; padding: 16px 32px;
      display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 16px;
    }
    .brand-link {
      display: inline-flex; align-items: center; gap: 11px; text-decoration: none;
      justify-self: start;
    }
    .brand-link .wordmark-text { font-size: 16px; }
    .nav-links { display: flex; align-items: center; gap: 36px; list-style: none; margin: 0; padding: 0; }
    .nav-links a {
      font-size: 13.5px; font-weight: 500; color: var(--text-secondary); text-decoration: none;
      padding-bottom: 2px; border-bottom: 1.5px solid transparent;
      transition: color 0.18s ease, border-color 0.18s ease;
    }
    .nav-links a:hover, .nav-links a:focus-visible { color: var(--text); border-bottom-color: var(--violet); }
    .nav-cta-wrap { justify-self: end; display: flex; align-items: center; gap: 10px; }

    /* Buttons */
    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      border-radius: 8px; font-family: inherit; font-weight: 500; font-size: 14px;
      text-decoration: none; cursor: pointer; white-space: nowrap;
      border: 1px solid transparent;
      transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease;
    }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .btn-primary { background: var(--silver-light); color: #07080c; padding: 10px 20px; }
    .btn-primary:hover:not(:disabled) { background: #e2e8f0; }
    .btn-accent { background: var(--violet-strong); color: #ffffff; padding: 10px 20px; }
    .btn-accent:hover:not(:disabled) { background: var(--violet); }
    .btn-outline { background: transparent; color: var(--text); border-color: var(--border-strong); padding: 10px 20px; }
    .btn-outline:hover:not(:disabled) { background: rgba(255, 255, 255, 0.05); border-color: var(--silver-mid); }
    .btn-danger { background: var(--err-bg); color: var(--err); border-color: var(--err-border); padding: 8px 14px; font-size: 12.5px; }
    .btn-sm { padding: 7px 14px; font-size: 12.5px; }
    .btn-lg { padding: 13px 26px; font-size: 14.5px; font-weight: 600; }

    /* Status Badges */
    .badge {
      display: inline-flex; align-items: center; gap: 7px; padding: 5px 11px;
      border-radius: 9999px; font-size: 12px; font-weight: 500; line-height: 1.2;
      background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary);
    }
    .badge.ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .badge.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .badge.violet { background: var(--violet-soft); border-color: var(--violet-border); color: var(--violet-text); }
    .badge.err { background: var(--err-bg); border-color: var(--err-border); color: var(--err); }
    .dot { width: 6px; height: 6px; border-radius: 9999px; background: currentColor; flex-shrink: 0; }
    .dot.pulse { animation: pulse-soft 1.6s ease-in-out infinite; }

    /* Hero Section — Restrained Enterprise Dark Foundation + Violet Orbital Motif */
    .hero {
      position: relative; overflow: hidden;
      padding: 152px 32px 92px;
      border-bottom: 1px solid var(--border);
      background:
        radial-gradient(ellipse 64% 50% at 50% -6%, rgba(124, 58, 237, 0.14), transparent 70%),
        var(--bg);
    }
    .hero-orbit {
      position: absolute; top: 50%; left: 50%; width: 920px; height: 420px;
      transform: translate(-50%, -44%) rotate(-14deg);
      pointer-events: none; opacity: 0.42;
    }
    .hero-inner {
      position: relative; z-index: 1; max-width: 1280px; margin: 0 auto;
      display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 48px; align-items: center;
    }
    .eyebrow {
      font-size: 11px; font-weight: 600; text-transform: uppercase;
      letter-spacing: 0.14em; color: var(--violet-text); margin-bottom: 14px;
    }
    .hero h1 {
      font-size: 56px; font-weight: 600; line-height: 1.06; letter-spacing: -0.035em;
      margin: 0 0 20px; color: var(--silver-light);
    }
    .hero h1 .muted-accent { color: var(--silver-dark); }
    .hero-sub {
      font-size: 17px; line-height: 1.65; color: var(--text-secondary);
      max-width: 600px; margin: 0 0 32px;
    }
    .hero-actions { display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 32px; }
    .hero-meta { display: flex; flex-wrap: wrap; gap: 10px; }

    /* Hero Right Summary Card */
    .hero-panel {
      background: var(--bg-elevated); border: 1px solid var(--border);
      border-radius: var(--radius-lg); padding: 26px;
    }
    .hero-panel-head {
      display: flex; align-items: center; justify-content: space-between;
      padding-bottom: 16px; margin-bottom: 16px; border-bottom: 1px solid var(--border);
    }
    .hero-panel-title { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--text-muted); }
    .pillar-list { display: flex; flex-direction: column; gap: 14px; }
    .pillar-item { display: grid; grid-template-columns: 28px 1fr; gap: 12px; align-items: start; }
    .pillar-num { font-size: 12px; font-weight: 600; color: var(--violet-text); padding-top: 2px; font-variant-numeric: tabular-nums; }
    .pillar-item strong { display: block; font-size: 14px; font-weight: 600; color: var(--text); margin-bottom: 2px; }
    .pillar-item span { font-size: 13px; color: var(--text-muted); line-height: 1.45; }

    /* Section Shell */
    .section { max-width: 1280px; margin: 0 auto; padding: 76px 32px; border-top: 1px solid var(--border); scroll-margin-top: 72px; }
    .section:first-of-type { border-top: none; }
    #memory { scroll-margin-top: 84px; }
    .section-header {
      display: flex; justify-content: space-between; align-items: flex-end;
      flex-wrap: wrap; gap: 16px; margin-bottom: 28px;
    }
    .section-title { font-size: 34px; font-weight: 600; line-height: 1.12; letter-spacing: -0.025em; margin: 0; color: var(--silver-light); }
    .section-sub { font-size: 14.5px; line-height: 1.6; color: var(--text-muted); max-width: 460px; margin: 0; }

    /* Balanced 6-Column Module Rail */
    .team-rail {
      display: grid; grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 1px; background: var(--border); border: 1px solid var(--border);
      border-radius: 12px; overflow: hidden; margin-bottom: 16px;
    }
    .rail-item {
      border: none; background: var(--bg-elevated); padding: 14px 16px; text-align: left;
      cursor: pointer; display: flex; flex-direction: column; gap: 5px;
      border-top: 2px solid transparent;
      transition: background-color 0.16s ease, border-color 0.16s ease;
    }
    .rail-item:hover { background: var(--bg-surface); }
    .rail-item.active { background: var(--bg-surface); border-top-color: var(--violet); }
    .rail-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
    .rail-num { font-size: 11px; font-weight: 600; color: var(--text-muted); font-variant-numeric: tabular-nums; }
    .rail-item.active .rail-num { color: var(--violet-text); }
    .rail-tag { font-size: 9.5px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-muted); }
    .rail-name { font-size: 13px; font-weight: 600; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

    /* Architectural Stepper */
    .stepper {
      display: flex; align-items: center; justify-content: space-between;
      padding: 12px 20px; border: 1px solid var(--border); border-radius: 12px;
      background: var(--bg-elevated); margin-bottom: 16px; overflow-x: auto;
    }
    .step-stage {
      display: inline-flex; align-items: center; gap: 8px; flex-shrink: 0;
      font-size: 12.5px; font-weight: 500; color: var(--text-muted); padding: 3px 2px;
    }
    .step-stage .s-dot {
      width: 21px; height: 21px; border-radius: 9999px;
      border: 1px solid var(--border-strong); background: var(--bg-input);
      display: inline-flex; align-items: center; justify-content: center;
      font-size: 10px; font-weight: 600; color: var(--text-muted); font-variant-numeric: tabular-nums;
    }
    .step-stage.done { color: var(--ok); }
    .step-stage.done .s-dot { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .step-stage.paused { color: var(--warn); }
    .step-stage.paused .s-dot { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .step-stage.active { color: var(--text); }
    .step-stage.active .s-dot { background: var(--violet-soft); border-color: var(--violet); color: var(--violet-text); }
    .step-line { flex: 1; min-width: 18px; height: 1px; background: var(--border); margin: 0 12px; }

    /* Side-by-Side Workforce Workbench */
    .workbench {
      display: grid; grid-template-columns: minmax(360px, 43%) minmax(0, 57%);
      border: 1px solid var(--border); border-radius: var(--radius-lg);
      overflow: hidden; background: var(--bg-elevated); min-height: 560px;
    }
    .wb-left { background: var(--bg-elevated); border-right: 1px solid var(--border); display: flex; flex-direction: column; min-width: 0; }
    .wb-right { background: #0b0d13; display: flex; flex-direction: column; min-width: 0; }

    .composer-pane { padding: 22px 24px 18px; border-bottom: 1px solid var(--border); }
    .composer-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 6px; }
    .composer-title { font-size: 20px; font-weight: 600; letter-spacing: -0.02em; margin: 0; color: var(--silver-light); }
    .composer-desc { font-size: 13px; line-height: 1.5; color: var(--text-muted); margin: 0 0 12px; }
    .presets { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    .preset-chip {
      font-size: 11.5px; font-weight: 500; padding: 5px 10px; border-radius: 6px;
      background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary);
      cursor: pointer; transition: border-color 0.16s ease, color 0.16s ease;
    }
    .preset-chip:hover { border-color: var(--violet-border); color: var(--text); }
    .field-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 8px; }
    .field-label {
      display: block; font-size: 11px; font-weight: 600; letter-spacing: 0.06em;
      text-transform: uppercase; color: var(--text-muted); margin-bottom: 5px;
    }
    input, textarea {
      width: 100%; background: var(--bg-input); color: var(--text);
      border: 1px solid var(--border); border-radius: var(--radius-md); padding: 10px 12px;
      font-family: inherit; font-size: 13.5px; line-height: 1.5;
      transition: border-color 0.16s ease, box-shadow 0.16s ease;
    }
    input::placeholder, textarea::placeholder { color: #64748b; }
    input:focus, textarea:focus {
      outline: none; border-color: var(--violet); box-shadow: 0 0 0 3px var(--violet-soft);
    }
    textarea { min-height: 80px; max-height: 160px; resize: none; }
    .composer-actions { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
    .kbd-hint { font-size: 11px; color: var(--text-muted); }

    /* Execution Timeline */
    .timeline-pane { flex: 1; display: flex; flex-direction: column; padding: 16px 24px 18px; min-height: 220px; }
    .pane-subhead { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
    .pane-subhead .lbl { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--text-muted); }
    .timeline { position: relative; display: flex; flex-direction: column; gap: 10px; max-height: 310px; overflow-y: auto; padding-left: 18px; padding-right: 4px; }
    .timeline::before { content: ''; position: absolute; left: 5px; top: 8px; bottom: 8px; width: 1px; background: var(--border-strong); }
    .timeline.empty { padding-left: 0; }
    .timeline.empty::before { display: none; }
    .timeline-empty {
      font-size: 13px; color: var(--text-muted); line-height: 1.6;
      padding: 20px 14px; border: 1px dashed var(--border); border-radius: 10px;
      text-align: center; background: var(--bg-input);
    }
    .step-item {
      position: relative; background: var(--bg-surface); border: 1px solid var(--border);
      border-radius: 10px; padding: 10px 12px; animation: step-in 0.25s ease-out both;
    }
    .step-item::before {
      content: ''; position: absolute; left: -17px; top: 14px; width: 9px; height: 9px;
      border-radius: 9999px; background: var(--silver-mid); border: 2px solid var(--bg-elevated);
    }
    .step-item.kind-handoff::before { background: var(--violet); }
    .step-item.kind-router::before { background: var(--violet-text); }
    .step-item.kind-memory::before { background: var(--ok); }
    .step-item.kind-hitl::before { background: var(--warn); }
    .step-item.kind-hitl { background: var(--warn-bg); border-color: var(--warn-border); }
    .step-item.kind-memory { background: var(--ok-bg); border-color: var(--ok-border); }
    .step-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .step-title { font-size: 12.5px; font-weight: 600; color: var(--text); }
    .step-time { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10.5px; color: var(--text-muted); }
    .step-role { font-size: 10.5px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-muted); margin: 2px 0 4px; }
    .step-detail {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px;
      line-height: 1.48; color: var(--text-secondary); white-space: pre-wrap; word-break: break-word; margin: 0;
    }
    .step-details-toggle { margin-top: 4px; }
    .step-details-toggle summary { font-size: 11px; font-weight: 500; color: var(--violet-text); cursor: pointer; user-select: none; }

    /* Output Pane */
    .output-head { padding: 16px 24px; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; gap: 10px; }
    .output-head-left { display: flex; align-items: center; gap: 10px; }
    .output-head h4 { font-size: 16px; font-weight: 600; margin: 0; color: var(--silver-light); }
    .output-tools { display: flex; align-items: center; gap: 6px; }
    .output-scroll { flex: 1; padding: 24px; overflow-y: auto; max-height: 540px; display: flex; flex-direction: column; gap: 16px; }

    /* Human Approval Gate */
    .hitl-panel { display: none; border: 1px solid var(--warn-border); background: var(--warn-bg); border-radius: 12px; padding: 16px 18px; animation: step-in 0.28s ease-out both; }
    .hitl-panel.visible { display: block; }
    .hitl-title { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; color: var(--warn); margin-bottom: 8px; }
    .hitl-prompt {
      font-size: 13px; line-height: 1.55; color: #fefce8; white-space: pre-wrap;
      background: rgba(7, 8, 12, 0.55); border: 1px solid var(--warn-border);
      border-radius: 8px; padding: 10px 12px; margin-bottom: 10px; max-height: 170px; overflow: auto;
    }
    .hitl-btns { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }

    /* Markdown Output */
    .output-body { flex: 1; font-size: 14.5px; line-height: 1.72; color: var(--text); word-break: break-word; }
    .output-body p { margin: 0 0 12px; color: var(--text-secondary); }
    .output-body h1, .output-body h2, .output-body h3 { font-weight: 600; letter-spacing: -0.02em; line-height: 1.25; margin: 18px 0 8px; color: var(--silver-light); }
    .output-body h1 { font-size: 24px; }
    .output-body h2 { font-size: 19px; }
    .output-body h3 { font-size: 16px; }
    .output-body ul, .output-body ol { margin: 6px 0 14px; padding-left: 22px; }
    .output-body li { margin: 4px 0; color: var(--text-secondary); }
    .output-body code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; background: var(--bg-surface); border: 1px solid var(--border); border-radius: 5px; padding: 1px 6px; color: var(--silver-light); }
    .output-body pre { background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 14px; overflow-x: auto; font-size: 12.5px; line-height: 1.5; margin: 10px 0 14px; }
    .output-body pre code { background: none; border: none; padding: 0; }
    .output-body a { color: var(--violet-text); text-decoration: underline; text-underline-offset: 3px; }
    .output-empty { height: 100%; min-height: 280px; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; gap: 14px; color: var(--text-muted); }
    .output-empty h5 { font-size: 18px; font-weight: 600; margin: 0; color: var(--silver-light); }
    .guide-steps { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; font-size: 12px; }
    .guide-steps span { padding: 5px 11px; border-radius: 6px; background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary); }
    .raw-pre { margin: 0; background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 14px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; line-height: 1.55; white-space: pre-wrap; color: var(--text-secondary); }

    /* Session Footer */
    .wb-footer { border-top: 1px solid var(--border); background: var(--bg-elevated); padding: 12px 24px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; }
    .threads-bar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .thread-chip { border: 1px solid var(--border); background: var(--bg-surface); color: var(--text-secondary); border-radius: 6px; padding: 4px 10px; font-size: 11.5px; font-weight: 500; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; }
    .thread-chip:hover { border-color: var(--violet-border); color: var(--text); }
    .thread-chip .t-dot { width: 6px; height: 6px; border-radius: 9999px; background: var(--ok); }
    .thread-chip .t-dot.interrupted { background: var(--warn); }
    .thread-chip .t-dot.error { background: var(--err); }
    .session-meta { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-muted); }

    /* Architectural Registry */
    .index-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
    .index-row {
      display: grid; grid-template-columns: 36px 1fr auto; align-items: center; gap: 14px;
      padding: 18px 20px; border: 1px solid var(--border); border-radius: 12px;
      background: var(--bg-elevated); transition: border-color 0.16s ease, background-color 0.16s ease;
    }
    .index-row:hover { border-color: var(--violet-border); background: var(--bg-surface); }
    .index-num { font-size: 12px; font-weight: 600; color: var(--violet-text); font-variant-numeric: tabular-nums; }
    .index-name { font-size: 15.5px; font-weight: 600; color: var(--silver-light); }
    .index-path { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-muted); margin-top: 3px; word-break: normal; overflow-wrap: break-word; }

    /* Brand Identity Preview Row */
    .brand-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
    .brand-card { background: var(--bg-elevated); border: 1px solid var(--border); border-radius: 12px; padding: 18px; display: flex; flex-direction: column; gap: 12px; }
    .brand-preview { height: 84px; border-radius: 8px; display: flex; align-items: center; justify-content: center; border: 1px solid var(--border); padding: 12px; }
    .brand-preview.dark { background: #090a0f; }
    .brand-preview.light { background: #f8fafc; }
    .brand-preview img { max-height: 54px; max-width: 100%; }
    .brand-card strong { font-size: 13px; color: var(--text); display: block; }
    .brand-card span { font-size: 12px; color: var(--text-muted); }

    /* KPI Strip & Auxiliary Cards */
    .kpi-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin-bottom: 20px; }
    .kpi-card { background: var(--bg-elevated); border: 1px solid var(--border); border-radius: 12px; padding: 22px 24px; display: flex; flex-direction: column; justify-content: space-between; }
    .kpi-label { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--text-muted); margin-bottom: 6px; }
    .kpi-value { font-size: 32px; font-weight: 600; letter-spacing: -0.025em; line-height: 1.1; min-height: 36px; display: flex; align-items: flex-end; color: var(--silver-light); }
    .kpi-sub { font-size: 12px; color: var(--text-muted); margin-top: 6px; }

    .aux-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
    .panel { background: var(--bg-elevated); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 24px; display: flex; flex-direction: column; gap: 12px; }
    .panel h3 { font-size: 20px; font-weight: 600; letter-spacing: -0.015em; margin: 0; color: var(--silver-light); }
    .panel p { margin: 0; font-size: 13.5px; line-height: 1.55; color: var(--text-muted); }
    .search-row { display: flex; gap: 8px; }
    .result-list { display: flex; flex-direction: column; gap: 8px; max-height: 260px; overflow-y: auto; }
    .result-card { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; }
    .result-card a { font-size: 13.5px; font-weight: 600; color: var(--silver-light); text-decoration: none; }
    .result-card a:hover { color: var(--violet-text); text-decoration: underline; }
    .result-card .rc-meta { font-size: 10px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--violet-text); margin: 3px 0 5px; }
    .result-card p { font-size: 12.5px; line-height: 1.5; color: var(--text-secondary); margin: 0; }

    .eval-row { display: flex; justify-content: space-between; align-items: center; gap: 10px; background: var(--bg-surface); border: 1px solid var(--border); border-radius: 10px; padding: 10px 14px; }
    .eval-row strong { font-size: 13px; color: var(--text); }
    .eval-row .ev-sub { font-size: 11.5px; color: var(--text-muted); }

    .memory-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-top: 6px; }
    .mem-col { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
    .mem-col h4 { font-size: 14px; font-weight: 600; margin: 0 0 10px; color: var(--silver-light); }
    .mem-entry { font-size: 12.5px; line-height: 1.5; color: var(--text-secondary); padding: 8px 0; border-top: 1px solid var(--border); }
    .mem-entry:first-of-type { border-top: none; padding-top: 2px; }

    /* Footer */
    footer {
      border-top: 1px solid var(--border); padding: 44px 32px;
      background: var(--bg-elevated);
    }
    .footer-inner {
      max-width: 1280px; margin: 0 auto;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px;
    }
    .footer-note { font-size: 12.5px; color: var(--text-muted); max-width: 600px; line-height: 1.55; }
    .footer-links { display: flex; gap: 18px; flex-wrap: wrap; }
    .footer-links a { font-size: 12.5px; color: var(--text-secondary); text-decoration: none; }
    .footer-links a:hover { color: var(--violet-text); }

    /* Responsive */
    @media (max-width: 1100px) {
      .hero-inner { grid-template-columns: 1fr; }
      .team-rail { grid-template-columns: repeat(3, minmax(0, 1fr)); }
      .workbench { grid-template-columns: 1fr; }
      .wb-left { border-right: none; border-bottom: 1px solid var(--border); }
      .brand-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .memory-grid { grid-template-columns: 1fr; }
    }
    @media (max-width: 900px) {
      .index-grid, .aux-grid, .kpi-grid { grid-template-columns: 1fr; }
      .nav-links { display: none; }
      .nav-inner { grid-template-columns: 1fr auto; }
    }
    @media (max-width: 640px) {
      .team-rail { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .brand-grid, .field-grid { grid-template-columns: 1fr; }
      .nav-inner { padding: 14px 20px; }
      .hero { padding: 118px 20px 64px; }
      .hero h1 { font-size: 38px; }
      .section { padding: 56px 20px; }
      .section-title { font-size: 28px; }
      .composer-pane, .timeline-pane, .output-head, .output-scroll { padding: 18px; }
    }
  </style>
</head>
<body>
  <!-- Persistent Header -->
  <header class="nav-shell">
    <nav class="nav-inner">
      <a href="#top" class="brand-link" aria-label="KRICHVORA home">
        <img src="/brand/krichvora-mark-dark.svg" alt="" width="30" height="30" />
        <span class="wordmark-text">KRICHVORA</span>
      </a>
      <ul class="nav-links">
        <li><a href="#studio">Workforce Studio</a></li>
        <li><a href="#agents">Capabilities</a></li>
        <li><a href="#evaluations">Evaluations</a></li>
        <li><a href="#brand">Brand System</a></li>
      </ul>
      <div class="nav-cta-wrap">
        <a href="#studio" class="btn btn-primary btn-sm">Open Studio</a>
      </div>
    </nav>
  </header>

  <!-- Hero Section -->
  <section class="hero" id="top">
    <!-- Subtle Geometric Violet Orbital Motif (no star element, no excessive glow) -->
    <svg class="hero-orbit" viewBox="0 0 920 420" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <ellipse cx="460" cy="210" rx="430" ry="138" stroke="rgba(203,213,225,0.16)" stroke-width="1"/>
      <ellipse cx="460" cy="210" rx="330" ry="104" stroke="#8b5cf6" stroke-opacity="0.48" stroke-width="1.4"/>
      <ellipse cx="460" cy="210" rx="220" ry="68" stroke="rgba(167,139,250,0.28)" stroke-width="1"/>
    </svg>

    <div class="hero-inner">
      <div>
        <div class="eyebrow">AI Workforce Platform</div>
        <h1>Turn complex work into <span class="muted-accent">coordinated intelligent execution.</span></h1>
        <p class="hero-sub">
          KRICHVORA coordinates intelligent agents, models, business context, and authorized tools
          to help professionals and businesses complete real work—with verification, human oversight,
          and traceable execution.
        </p>
        <div class="hero-actions">
          <a href="#studio" class="btn btn-primary btn-lg">Open Workforce Studio</a>
          <a href="#agents" class="btn btn-outline btn-lg">Explore Capabilities</a>
        </div>
        <div class="hero-meta" id="status-badges">
          <span class="badge"><span class="dot pulse"></span> Checking active runtime…</span>
        </div>
      </div>

      <aside class="hero-panel" aria-label="Platform principles">
        <div class="hero-panel-head">
          <span class="hero-panel-title">Operating Principles</span>
          <span class="badge violet">Phase 1 Foundation</span>
        </div>
        <div class="pillar-list">
          <div class="pillar-item">
            <span class="pillar-num">01</span>
            <div>
              <strong>Coordinated Execution</strong>
              <span>Specialized agents collaborate through explicit routing instead of isolated one-off replies.</span>
            </div>
          </div>
          <div class="pillar-item">
            <span class="pillar-num">02</span>
            <div>
              <strong>Verified Outputs</strong>
              <span>Retrieval grading and grounding checks help catch unsupported claims before delivery.</span>
            </div>
          </div>
          <div class="pillar-item">
            <span class="pillar-num">03</span>
            <div>
              <strong>Human Oversight</strong>
              <span>Sensitive actions and clarifications pause for explicit review, edits, or approval.</span>
            </div>
          </div>
          <div class="pillar-item">
            <span class="pillar-num">04</span>
            <div>
              <strong>Visible &amp; Measurable</strong>
              <span>Every handoff, tool call, memory update, and evaluation score is surfaced transparently.</span>
            </div>
          </div>
        </div>
      </aside>
    </div>
  </section>

  <!-- Live Workforce Studio -->
  <section class="section" id="studio">
    <div class="section-header">
      <div>
        <div class="eyebrow">Workforce Studio</div>
        <h2 class="section-title">Execute and inspect coordinated work</h2>
      </div>
      <p class="section-sub">
        Select an operational workflow to stream routing decisions, tool calls, memory updates, and human approval checkpoints in real time.
      </p>
    </div>

    <div class="team-rail" id="team-rail"></div>
    <div class="stepper" id="stepper"></div>

    <div class="workbench">
      <div class="wb-left">
        <div class="composer-pane">
          <div class="composer-head">
            <h3 class="composer-title" id="wf-title">Customer Operations</h3>
            <span class="badge" id="stream-badge"><span class="dot"></span> Idle</span>
          </div>
          <p class="composer-desc" id="wf-desc">Verifies account identity → Recalls customer history → Coordinates catalog and billing specialists → Updates profile memory.</p>
          <div class="presets" id="preset-chips"></div>

          <div id="input-standard">
            <label class="field-label" for="wf-prompt">Work Objective</label>
            <textarea id="wf-prompt" placeholder="Describe the task you want KRICHVORA to coordinate..."></textarea>
          </div>

          <div id="input-email" style="display:none;">
            <div class="field-grid">
              <div>
                <label class="field-label" for="em-author">Sender</label>
                <input id="em-author" value="alice@company.com" />
              </div>
              <div>
                <label class="field-label" for="em-subject">Subject</label>
                <input id="em-subject" value="Can we meet tomorrow at 2 PM?" />
              </div>
            </div>
            <label class="field-label" for="em-body">Message Thread</label>
            <textarea id="em-body">Hi, are you free tomorrow at 2 PM for a 30-minute API review?</textarea>
          </div>

          <div class="composer-actions">
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
              <button class="btn btn-accent btn-sm" id="run-btn" onclick="startWorkflow()">Run Workflow</button>
              <button class="btn btn-outline btn-sm" onclick="clearStudio()">Reset</button>
            </div>
            <span class="kbd-hint">Ctrl / ⌘ + Enter</span>
          </div>
        </div>

        <div class="timeline-pane">
          <div class="pane-subhead">
            <span class="lbl">Execution Trace</span>
            <span class="badge" id="step-counter" style="padding:3px 9px;font-size:11px;">0 steps</span>
          </div>
          <div class="timeline empty" id="timeline">
            <div class="timeline-empty">
              Routing decisions, specialist handoffs, tool calls, and memory updates appear here as the workflow runs.
            </div>
          </div>
        </div>
      </div>

      <div class="wb-right">
        <div class="output-head">
          <div class="output-head-left">
            <h4>Deliverable</h4>
            <span class="badge" id="timer-pill" style="display:none;padding:3px 9px;font-size:11px;"></span>
          </div>
          <div class="output-tools">
            <button class="btn btn-outline btn-sm" id="toggle-raw-btn" onclick="toggleRaw()">Raw</button>
            <button class="btn btn-outline btn-sm" id="copy-btn" onclick="copyOutput()">Copy</button>
          </div>
        </div>

        <div class="output-scroll">
          <div class="hitl-panel" id="hitl-panel">
            <div class="hitl-title">Paused — Human Review Required</div>
            <div class="hitl-prompt" id="hitl-prompt"></div>
            <label class="field-label" for="hitl-input">Response or edited action payload</label>
            <textarea id="hitl-input" placeholder="Provide your decision note, clarification, or edited payload..."></textarea>
            <div class="hitl-btns" id="hitl-btns"></div>
          </div>

          <div class="output-body" id="output-body">
            <div class="output-empty">
              <h5>Ready to execute</h5>
              <div class="guide-steps">
                <span>1. Select a module</span>
                <span>2. Set an objective</span>
                <span>3. Inspect &amp; approve</span>
              </div>
            </div>
          </div>
          <pre class="raw-pre" id="output-raw" style="display:none;"></pre>
        </div>

        <div class="wb-footer">
          <div class="threads-bar" id="threads-bar">
            <span class="session-meta">No runs in this session yet.</span>
          </div>
          <span class="session-meta" id="thread-label">new session</span>
        </div>
      </div>
    </div>
  </section>

  <!-- Capabilities Registry -->
  <section class="section" id="agents">
    <div class="section-header">
      <div>
        <div class="eyebrow">Workflow Registry</div>
        <h2 class="section-title">Ten registered execution graphs</h2>
      </div>
      <p class="section-sub">
        All workflows are registered in <code>langgraph.json</code> and available through both this workspace and LangGraph Studio.
      </p>
    </div>
    <div class="index-grid" id="graph-list"></div>
  </section>

  <!-- Evaluations, Retrieval & Memory -->
  <section class="section" id="evaluations">
    <div class="section-header">
      <div>
        <div class="eyebrow">Governance &amp; Quality</div>
        <h2 class="section-title">Evaluations, retrieval &amp; memory</h2>
      </div>
      <p class="section-sub">
        Automated checks written to <code>eval_results.json</code>, external web retrieval, and persistent context recalled across sessions.
      </p>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Evaluation Score</div>
        <div class="kpi-value" id="kpi-score">—</div>
        <div class="kpi-sub" id="kpi-mode">Loading latest results…</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Checks Passed</div>
        <div class="kpi-value" id="kpi-passed">—</div>
        <div class="kpi-sub">Inbox triage &amp; grounded Q&amp;A</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Active Model</div>
        <div class="kpi-value" id="kpi-model" style="font-size:26px;">—</div>
        <div class="kpi-sub" id="kpi-search">Web retrieval ready</div>
      </div>
    </div>

    <div class="aux-grid">
      <article class="panel">
        <div class="eyebrow">External Retrieval</div>
        <h3>Web Search</h3>
        <p>Uses DuckDuckGo, Instant Answer, documentation fallback, and Wikipedia (upgrades to Tavily when configured).</p>
        <div class="search-row">
          <input id="search-q" value="LangGraph multi-agent workflows" placeholder="Search external sources..." />
          <button class="btn btn-primary btn-sm" onclick="runQuickSearch()">Search</button>
        </div>
        <div class="result-list" id="search-results">
          <div class="result-card">
            <p style="margin-bottom:8px;">Quick queries:</p>
            <div class="presets" style="margin-bottom:0;">
              <button class="preset-chip" onclick="document.getElementById('search-q').value='LangGraph multi-agent workflows';runQuickSearch()">Multi-agent orchestration</button>
              <button class="preset-chip" onclick="document.getElementById('search-q').value='Deep Agents harness';runQuickSearch()">Agent harness</button>
              <button class="preset-chip" onclick="document.getElementById('search-q').value='Self-Corrective RAG';runQuickSearch()">Grounded RAG</button>
            </div>
          </div>
        </div>
      </article>

      <article class="panel">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">
          <div>
            <div class="eyebrow">Automated Checks</div>
            <h3>Evaluation Suite</h3>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="btn btn-outline btn-sm" onclick="runEval(true)">Dry-Run</button>
            <button class="btn btn-primary btn-sm" onclick="runEval(false)">Run Live</button>
          </div>
        </div>
        <p>Verify workflow wiring offline or score live outputs with the active model.</p>
        <div class="result-list" id="eval-results"></div>
      </article>
    </div>

    <article class="panel" id="memory" style="margin-top:16px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
        <div>
          <div class="eyebrow">Context Store</div>
          <h3>Persistent Memory</h3>
          <p>Context retained across runs by Executive Inbox, Customer Operations, and Strategy &amp; Content.</p>
        </div>
        <div style="display:flex;gap:8px;">
          <button class="btn btn-outline btn-sm" onclick="loadMemory()">Refresh</button>
          <button class="btn btn-outline btn-sm" onclick="toggleMemRaw()">JSON</button>
        </div>
      </div>
      <div class="memory-grid" id="mem-cards"></div>
      <pre class="raw-pre" id="mem-raw" style="display:none;max-height:220px;overflow:auto;"></pre>
    </article>
  </section>

  <!-- Phase 1 Brand System Preview -->
  <section class="section" id="brand">
    <div class="section-header">
      <div>
        <div class="eyebrow">Phase 1 Identity System</div>
        <h2 class="section-title">KRICHVORA brand assets</h2>
      </div>
      <p class="section-sub">
        Geometric K symbol, metallic silver wordmark, and selective violet orbital accent. Formal trademark &amp; legal clearance remains pending prior to commercial launch.
      </p>
    </div>
    <div class="brand-grid">
      <div class="brand-card">
        <div class="brand-preview dark"><img src="/brand/krichvora-wordmark.svg" alt="KRICHVORA wordmark" /></div>
        <div><strong>Primary Wordmark</strong><span>Dark surfaces · <a href="/brand/krichvora-wordmark.svg" target="_blank" style="color:var(--violet-text);">SVG</a></span></div>
      </div>
      <div class="brand-card">
        <div class="brand-preview dark"><img src="/brand/krichvora-mark-dark.svg" alt="KRICHVORA dark mark" /></div>
        <div><strong>Symbol — Dark</strong><span>App icon &amp; favicon · <a href="/brand/krichvora-mark-dark.svg" target="_blank" style="color:var(--violet-text);">SVG</a></span></div>
      </div>
      <div class="brand-card">
        <div class="brand-preview light"><img src="/brand/krichvora-mark-light.svg" alt="KRICHVORA light mark" /></div>
        <div><strong>Symbol — Light</strong><span>Docs &amp; decks · <a href="/brand/krichvora-mark-light.svg" target="_blank" style="color:var(--violet-text);">SVG</a></span></div>
      </div>
      <div class="brand-card">
        <div class="brand-preview light"><img src="/brand/krichvora-mark-mono.svg" alt="KRICHVORA monochrome mark" /></div>
        <div><strong>Monochrome Mark</strong><span>Single-color use · <a href="/brand/krichvora-mark-mono.svg" target="_blank" style="color:var(--violet-text);">SVG</a></span></div>
      </div>
    </div>
  </section>

  <!-- Footer -->
  <footer>
    <div class="footer-inner">
      <div>
        <a href="#top" class="brand-link" style="margin-bottom:8px;">
          <img src="/brand/krichvora-mark-dark.svg" alt="" width="24" height="24" />
          <span class="wordmark-text" style="font-size:14px;">KRICHVORA</span>
        </a>
        <div class="footer-note">
          AI Workforce Platform — Turn complex work into coordinated intelligent execution.
          KRICHVORA is the selected working product name; formal trademark and legal clearance remain pending before commercial release.
        </div>
      </div>
      <div class="footer-links">
        <a href="/brand/brand-tokens.json" target="_blank">Design Tokens</a>
        <a href="/brand/krichvora-wordmark.svg" target="_blank">Wordmark SVG</a>
        <a href="/api/health" target="_blank">API Health</a>
        <a href="/api/status" target="_blank">Runtime Status</a>
      </div>
    </div>
  </footer>

  <script>
    let WORKFLOWS = {};
    let activeWf = 'music_store';
    let currentThreadId = null;
    let pendingInterrupt = null;
    let isRunning = false;
    let stepCount = 0;
    let rawOutputText = '';
    let showRaw = false;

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

    const esc = (s) => String(s ?? '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

    document.addEventListener('keydown', (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
        const tag = document.activeElement?.id;
        if (['wf-prompt', 'em-body', 'em-subject', 'em-author'].includes(tag)) {
          e.preventDefault();
          startWorkflow();
        }
      }
    });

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
        const blockMatch = line.match(/^\u0000BLOCK(\d+)\u0000$/);
        if (blockMatch) { closeList(); html += blocks[Number(blockMatch[1])]; continue; }
        if (line.startsWith('### ')) { closeList(); html += `<h3>${fmtInline(line.slice(4))}</h3>`; continue; }
        if (line.startsWith('## ')) { closeList(); html += `<h2>${fmtInline(line.slice(3))}</h2>`; continue; }
        if (line.startsWith('# ')) { closeList(); html += `<h1>${fmtInline(line.slice(2))}</h1>`; continue; }
        if (/^[-*]\s+/.test(line)) {
          if (listType !== 'ul') { closeList(); html += '<ul>'; listType = 'ul'; }
          html += `<li>${fmtInline(line.replace(/^[-*]\s+/, ''))}</li>`;
          continue;
        }
        if (/^\d+\.\s+/.test(line)) {
          if (listType !== 'ol') { closeList(); html += '<ol>'; listType = 'ol'; }
          html += `<li>${fmtInline(line.replace(/^\d+\.\s+/, ''))}</li>`;
          continue;
        }
        closeList();
        html += `<p>${fmtInline(line)}</p>`;
      }
      closeList();
      return html;
    }

    async function loadStatus() {
      const r = await fetch('/api/status').then(x => x.json());
      WORKFLOWS = r.workflows || {};
      const prov = r.provider || {};
      const cls = prov.provider === 'unconfigured' ? 'warn' : 'ok';
      document.getElementById('status-badges').innerHTML =
        `<span class="badge ${cls}"><span class="dot pulse"></span> Active model · ${esc(prov.model)}</span>` +
        `<span class="badge">Retrieval · ${esc(prov.search_backend)}</span>` +
        `<span class="badge violet">10 Workflows · Human Oversight</span>`;

      document.getElementById('kpi-model').textContent = prov.model || prov.provider || '—';
      document.getElementById('kpi-search').textContent = prov.search_backend || 'Web retrieval ready';

      document.getElementById('team-rail').innerHTML = Object.entries(WORKFLOWS).map(([key, meta]) => `
        <button class="rail-item ${key === activeWf ? 'active' : ''}" data-wf="${esc(key)}" onclick="selectWorkflow('${esc(key)}')">
          <div class="rail-top">
            <span class="rail-num">${esc(meta.index || '•')}</span>
            <span class="rail-tag">${esc(meta.tag || meta.kind)}</span>
          </div>
          <div class="rail-name">${esc(meta.short_label || meta.label)}</div>
        </button>
      `).join('');

      document.getElementById('graph-list').innerHTML = Object.entries(r.graphs || {})
        .map(([name, path], i) => {
          const num = String(i + 1).padStart(2, '0');
          const wf = GRAPH_TO_WF[name];
          const action = wf
            ? `<button class="btn btn-outline btn-sm" onclick="jumpToWorkflow('${wf}')">Launch</button>`
            : `<span style="font-size:11.5px;color:var(--text-muted);">Sub-workflow</span>`;
          return `
            <div class="index-row">
              <div class="index-num">${num}</div>
              <div>
                <div class="index-name">${esc(name)}</div>
                <div class="index-path">${esc(path).replace(/\//g, '/<wbr>')}</div>
              </div>
              <div>${action}</div>
            </div>
          `;
        }).join('');

      selectWorkflow(activeWf);
      refreshThreads();
    }

    function jumpToWorkflow(wf) {
      selectWorkflow(wf);
      document.getElementById('studio').scrollIntoView({ behavior: 'smooth' });
    }

    function renderStepper(wf, activeNode = '', status = '') {
      const meta = WORKFLOWS[wf] || {};
      const stages = meta.pipeline || [];
      const keys = meta.pipeline_keys || [];
      document.getElementById('stepper').innerHTML = stages.map((label, i) => {
        const key = (keys[i] || label).toLowerCase();
        const nodeLc = (activeNode || '').toLowerCase();
        let cls = 'step-stage';
        if (nodeLc && (nodeLc.includes(key) || key.includes(nodeLc.split('_')[0]))) {
          cls += status === 'paused' ? ' paused' : (status === 'running' ? ' active' : ' done');
        }
        return `<div class="${cls}"><span class="s-dot">${String(i + 1).padStart(2, '0')}</span><span>${esc(label)}</span></div>` +
          (i < stages.length - 1 ? `<div class="step-line"></div>` : '');
      }).join('');
    }

    function selectWorkflow(wf) {
      activeWf = wf;
      document.querySelectorAll('.rail-item').forEach(b => b.classList.toggle('active', b.dataset.wf === wf));
      const meta = WORKFLOWS[wf] || {};
      document.getElementById('wf-title').textContent = meta.label || wf;
      document.getElementById('wf-desc').textContent = meta.description || '';
      renderStepper(wf);

      const isEmail = wf === 'email';
      document.getElementById('input-email').style.display = isEmail ? 'block' : 'none';
      document.getElementById('input-standard').style.display = isEmail ? 'none' : 'block';

      const chips = PRESETS[wf] || [];
      document.getElementById('preset-chips').innerHTML = chips
        .map((c, idx) => `<button class="preset-chip" onclick="applyPreset(${idx})">${esc(c.label)}</button>`)
        .join('');
      if (chips.length) applyPreset(0);
      hideHitl();
    }

    function applyPreset(idx) {
      const p = (PRESETS[activeWf] || [])[idx];
      if (!p) return;
      if (activeWf === 'email') {
        document.getElementById('em-author').value = p.author || '';
        document.getElementById('em-subject').value = p.subject || '';
        document.getElementById('em-body').value = p.body || '';
      } else {
        document.getElementById('wf-prompt').value = p.text || '';
      }
    }

    function setBadge(label, cls = '', pulse = false) {
      const b = document.getElementById('stream-badge');
      b.className = `badge ${cls}`.trim();
      b.innerHTML = `<span class="dot ${pulse ? 'pulse' : ''}"></span> ${esc(label)}`;
    }

    function setOutput(text) {
      rawOutputText = text || '';
      const body = document.getElementById('output-body');
      const raw = document.getElementById('output-raw');
      if (!rawOutputText) {
        body.innerHTML = `<div class="output-empty"><h5>Ready to execute</h5><div class="guide-steps"><span>1. Select a module</span><span>2. Set an objective</span><span>3. Inspect &amp; approve</span></div></div>`;
        raw.textContent = '';
        return;
      }
      body.innerHTML = renderMarkdown(rawOutputText);
      raw.textContent = rawOutputText;
    }

    function toggleRaw() {
      showRaw = !showRaw;
      document.getElementById('output-body').style.display = showRaw ? 'none' : 'block';
      document.getElementById('output-raw').style.display = showRaw ? 'block' : 'none';
      document.getElementById('toggle-raw-btn').textContent = showRaw ? 'Formatted' : 'Raw';
    }

    function clearStudio() {
      currentThreadId = null;
      stepCount = 0;
      pendingInterrupt = null;
      document.getElementById('thread-label').textContent = 'new session';
      document.getElementById('timer-pill').style.display = 'none';
      document.getElementById('step-counter').textContent = '0 steps';
      setBadge('Idle');
      const tl = document.getElementById('timeline');
      tl.classList.add('empty');
      tl.innerHTML = '<div class="timeline-empty">Routing decisions, specialist handoffs, tool calls, and memory updates appear here as the workflow runs.</div>';
      setOutput('');
      renderStepper(activeWf);
      hideHitl();
    }

    function appendStep(step) {
      const tl = document.getElementById('timeline');
      if (stepCount === 0) { tl.innerHTML = ''; tl.classList.remove('empty'); }
      stepCount += 1;
      document.getElementById('step-counter').textContent = `${stepCount} step${stepCount === 1 ? '' : 's'}`;

      const detailText = String(step.detail || '').trim();
      const shortDetail = detailText.length > 180 ? detailText.slice(0, 180) + '…' : detailText;
      const detailHtml = detailText.length > 180
        ? `<pre class="step-detail">${esc(shortDetail)}</pre><details class="step-details-toggle"><summary>Show full detail</summary><pre class="step-detail" style="margin-top:4px;">${esc(detailText)}</pre></details>`
        : `<pre class="step-detail">${esc(detailText)}</pre>`;

      const div = document.createElement('div');
      div.className = `step-item kind-${step.kind || 'agent'}`;
      div.innerHTML = `
        <div class="step-top">
          <span class="step-title">${esc(step.title)}</span>
          <span class="step-time">${step.elapsed_ms != null ? step.elapsed_ms + ' ms' : ''}</span>
        </div>
        <div class="step-role">${esc(step.agent_role)}</div>
        ${detailHtml}
      `;
      tl.appendChild(div);
      tl.scrollTop = tl.scrollHeight;
      renderStepper(activeWf, step.node, step.status);
    }

    function showHitl(intr) {
      pendingInterrupt = intr;
      document.getElementById('hitl-prompt').textContent = intr.prompt || 'Review required to continue.';
      const input = document.getElementById('hitl-input');
      input.value = (intr.action_requests && intr.action_requests[0] && intr.action_requests[0].args)
        ? JSON.stringify(intr.action_requests[0].args, null, 2)
        : '';
      const btns = document.getElementById('hitl-btns');
      btns.innerHTML = intr.hitl_mode === 'decision'
        ? `<button class="btn btn-primary btn-sm" onclick="resumeHitl('approve')">Approve</button>
           <button class="btn btn-outline btn-sm" onclick="resumeHitl('edit')">Edit &amp; Execute</button>
           <button class="btn btn-danger" onclick="resumeHitl('reject')">Reject</button>`
        : `<button class="btn btn-primary btn-sm" onclick="resumeHitl('reply')">Send Reply &amp; Continue</button>
           <button class="btn btn-outline btn-sm" onclick="resumeHitl('skip')">Skip / Close</button>`;
      document.getElementById('hitl-panel').classList.add('visible');
      isRunning = false;
      document.getElementById('run-btn').disabled = false;
      setBadge('Awaiting Review', 'warn', true);
    }

    function hideHitl() {
      pendingInterrupt = null;
      document.getElementById('hitl-panel').classList.remove('visible');
    }

    async function consumeSSE(url, payload) {
      isRunning = true;
      document.getElementById('run-btn').disabled = true;
      setBadge('Running…', 'violet', true);
      try {
        const resp = await fetch(url, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        if (!resp.ok || !resp.body) throw new Error(`HTTP ${resp.status}: ${await resp.text()}`);
        const reader = resp.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          const frames = buffer.split('\n\n');
          buffer = frames.pop() || '';
          for (const frame of frames) {
            if (!frame.trim()) continue;
            let ev = 'message', dataStr = '';
            for (const line of frame.split('\n')) {
              if (line.startsWith('event:')) ev = line.slice(6).trim();
              else if (line.startsWith('data:')) dataStr += line.slice(5).trim();
            }
            if (!dataStr) continue;
            try { handleSSE(ev, JSON.parse(dataStr)); } catch {}
          }
        }
      } catch (err) {
        appendStep({ title: 'Stream Error', agent_role: 'System', kind: 'hitl', detail: String(err), status: 'paused' });
        setBadge('Error', 'err');
      } finally {
        isRunning = false;
        document.getElementById('run-btn').disabled = false;
        refreshThreads();
        loadMemory();
      }
    }

    function handleSSE(ev, data) {
      if (ev === 'start') {
        currentThreadId = data.thread_id;
        document.getElementById('thread-label').textContent = currentThreadId;
        if (!data.is_resume) {
          stepCount = 0;
          const tl = document.getElementById('timeline');
          tl.innerHTML = ''; tl.classList.remove('empty');
          setOutput('Coordinating agents…');
          document.getElementById('timer-pill').style.display = 'none';
          hideHitl();
        }
      } else if (ev === 'step') {
        appendStep(data);
      } else if (ev === 'output') {
        setOutput(data.text || '');
      } else if (ev === 'interrupt') {
        showHitl(data);
      } else if (ev === 'error') {
        appendStep({ title: 'Runtime Error', agent_role: 'System', kind: 'hitl', detail: data.message, status: 'paused' });
        setBadge('Error', 'err');
      } else if (ev === 'done') {
        const tp = document.getElementById('timer-pill');
        tp.style.display = 'inline-flex';
        tp.textContent = `${(data.total_ms / 1000).toFixed(1)}s`;
        if (data.final_output) setOutput(data.final_output);
        if (data.status === 'interrupted') setBadge('Awaiting Review', 'warn', true);
        else setBadge('Completed', 'ok');
      }
    }

    async function startWorkflow() {
      if (isRunning) return;
      const payload = { thread_id: null };
      if (activeWf === 'email') {
        payload.email_input = {
          author: document.getElementById('em-author').value,
          to: 'me@company.com',
          subject: document.getElementById('em-subject').value,
          email_thread: document.getElementById('em-body').value,
        };
      } else {
        payload.message = document.getElementById('wf-prompt').value.trim();
        if (!payload.message) return;
      }
      await consumeSSE(`/api/stream/${activeWf}`, payload);
    }

    async function resumeHitl(action) {
      if (!currentThreadId || isRunning) return;
      const value = document.getElementById('hitl-input').value;
      hideHitl();
      await consumeSSE('/api/resume', { thread_id: currentThreadId, action, value });
    }

    async function refreshThreads() {
      const r = await fetch('/api/threads').then(x => x.json());
      const bar = document.getElementById('threads-bar');
      if (!r.threads || !r.threads.length) {
        bar.innerHTML = '<span class="session-meta">No runs in this session yet.</span>';
        return;
      }
      bar.innerHTML = r.threads.slice(0, 6).map(t => `
        <button class="thread-chip" onclick="openThread('${esc(t.thread_id)}')">
          <span class="t-dot ${esc(t.status)}"></span>
          ${esc(t.label)} · ${t.steps_count}
        </button>
      `).join('');
    }

    async function openThread(tid) {
      const t = await fetch(`/api/threads/${encodeURIComponent(tid)}`).then(x => x.json());
      if (t.error) return;
      selectWorkflow(t.workflow);
      currentThreadId = t.thread_id;
      document.getElementById('thread-label').textContent = tid;
      stepCount = 0;
      const tl = document.getElementById('timeline');
      tl.innerHTML = ''; tl.classList.remove('empty');
      (t.steps || []).forEach(appendStep);
      setOutput(t.final_output || '');
      if (t.pending_interrupt) showHitl(t.pending_interrupt);
      else { hideHitl(); setBadge(t.status === 'completed' ? 'Completed' : t.status, t.status === 'completed' ? 'ok' : ''); }
    }

    function copyOutput() {
      navigator.clipboard?.writeText(rawOutputText || '');
      const btn = document.getElementById('copy-btn');
      btn.textContent = 'Copied';
      setTimeout(() => { btn.textContent = 'Copy'; }, 1400);
    }

    async function runQuickSearch() {
      const box = document.getElementById('search-results');
      box.innerHTML = '<div class="result-card"><p>Searching…</p></div>';
      const r = await fetch('/api/search', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: document.getElementById('search-q').value }),
      }).then(x => x.json());
      if (!r.results || !r.results.length) {
        box.innerHTML = '<div class="result-card"><p>No results returned. Try a broader query.</p></div>';
        return;
      }
      box.innerHTML = r.results.map(item => `
        <div class="result-card">
          <a href="${esc(item.url)}" target="_blank" rel="noopener">${esc(item.title)}</a>
          <div class="rc-meta">${esc(item.source)}</div>
          <p>${esc(item.content)}</p>
        </div>
      `).join('');
    }

    function renderEvals(ev) {
      if (!ev || !ev.results) return;
      const scores = ev.results.filter(x => typeof x.score === 'number');
      const passed = scores.filter(x => x.score >= 1).length;
      document.getElementById('kpi-score').textContent =
        typeof ev.avg_score === 'number' ? `${Math.round(ev.avg_score * 100)}%` : 'Dry';
      document.getElementById('kpi-passed').textContent =
        scores.length ? `${passed} / ${scores.length}` : `${ev.results.length} wired`;
      const ts = String(ev.timestamp || '').replace('T', ' · ').slice(0, 19);
      document.getElementById('kpi-mode').textContent =
        `${ev.mode === 'live' ? 'Live run' : 'Offline dry-run'}${ts ? ' · ' + ts : ''}`;

      document.getElementById('eval-results').innerHTML = ev.results.map(row => {
        const ok = row.score === 1;
        const badgeCls = row.score === null ? '' : (ok ? 'ok' : 'warn');
        const badgeTxt = row.score === null ? 'Ready' : `${Math.round(row.score * 100)}%`;
        const detail = row.actual ? `${row.expected} → ${row.actual}` : (row.grounded ? 'Grounding verified' : 'Graph compiled');
        return `
          <div class="eval-row">
            <div>
              <strong>${esc(row.id)} · ${esc(row.suite)}</strong>
              <div class="ev-sub">${esc(detail)}${row.latency_s != null ? ' · ' + row.latency_s + 's' : ''}</div>
            </div>
            <span class="badge ${badgeCls}" style="padding:4px 9px;font-size:11px;">${badgeTxt}</span>
          </div>
        `;
      }).join('');
    }

    async function loadLatestEvals() {
      const ev = await fetch('/api/evals/latest').then(x => x.json());
      if (ev && ev.results) renderEvals(ev);
    }

    async function runEval(dry) {
      document.getElementById('eval-results').innerHTML =
        `<div class="result-card"><p>${dry ? 'Checking workflow wiring…' : 'Running live evaluations…'}</p></div>`;
      const ev = await fetch('/api/evals', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ dry_run: dry }),
      }).then(x => x.json());
      renderEvals(ev);
    }

    async function loadMemory() {
      const r = await fetch('/api/memory').then(x => x.json());
      document.getElementById('mem-raw').textContent = JSON.stringify(r, null, 2);

      const emailHtml = (r.email_memories || []).length
        ? r.email_memories.slice().reverse().map(m => `<div class="mem-entry">${esc(m)}</div>`).join('')
        : '<div class="mem-entry">No inbox notes recorded yet.</div>';

      const musicHtml = (r.music_profiles || []).length
        ? r.music_profiles.map(p => {
            const mem = (p.value && p.value.memory) || p.value || {};
            const prefs = Array.isArray(mem.music_preferences) ? mem.music_preferences.join(', ') : JSON.stringify(mem);
            return `<div class="mem-entry"><strong>Customer #${esc(mem.customer_id || p.namespace?.[1] || '?')}</strong><br/>${esc(prefs)}</div>`;
          }).join('')
        : '<div class="mem-entry">Run Customer Operations to store a profile.</div>';

      const deepHtml = (r.deep_agent_memories || []).length
        ? r.deep_agent_memories.map(d => `<div class="mem-entry"><strong>${esc(d.key)}</strong><br/>${esc(JSON.stringify(d.value).slice(0, 140))}</div>`).join('')
        : '<div class="mem-entry">Approve a Strategy &amp; Content write to store notes.</div>';

      document.getElementById('mem-cards').innerHTML = `
        <div class="mem-col"><h4>Executive Inbox Notes</h4>${emailHtml}</div>
        <div class="mem-col"><h4>Customer Profiles</h4>${musicHtml}</div>
        <div class="mem-col"><h4>Strategy Context Store</h4>${deepHtml}</div>
      `;
    }

    function toggleMemRaw() {
      const el = document.getElementById('mem-raw');
      el.style.display = el.style.display === 'none' ? 'block' : 'none';
    }

    loadStatus();
    loadLatestEvals();
    loadMemory();
  </script>
</body>
</html>
"""


async def favicon(request: Request) -> Response:
    icon = BRAND_DIR / "krichvora-mark-dark.svg"
    if icon.exists():
        return FileResponse(icon, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})
    return Response(status_code=204)


async def brand_asset(request: Request) -> Response:
    filename = request.path_params["filename"]
    media_type = _ALLOWED_BRAND_FILES.get(filename)
    if not media_type:
        return Response(status_code=404)
    target = BRAND_DIR / filename
    if not target.exists():
        return Response(status_code=404)
    return FileResponse(target, media_type=media_type, headers={"Cache-Control": "public, max-age=86400"})


async def index(request: Request) -> HTMLResponse:
    return HTMLResponse(INDEX_HTML)


async def api_health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "brand": "KRICHVORA", "provider": get_active_provider_info()["provider"]})


async def api_status(request: Request) -> JSONResponse:
    graphs = {}
    if LANGGRAPH_JSON.exists():
        graphs = json.loads(LANGGRAPH_JSON.read_text(encoding="utf-8")).get("graphs", {})
    return JSONResponse(
        {
            "ok": True,
            "brand": "KRICHVORA",
            "category": "AI Workforce Platform",
            "provider": get_active_provider_info(),
            "graphs": graphs,
            "workflows": WORKFLOW_META,
        }
    )


async def api_workflows(request: Request) -> JSONResponse:
    return JSONResponse({"workflows": WORKFLOW_META})


async def api_evals_latest(request: Request) -> JSONResponse:
    if EVAL_RESULTS_FILE.exists():
        try:
            return JSONResponse(json.loads(EVAL_RESULTS_FILE.read_text(encoding="utf-8")))
        except Exception:
            pass
    return JSONResponse({"results": []})


async def api_stream(request: Request) -> StreamingResponse:
    workflow = request.path_params["workflow"]
    data = await request.json()
    thread_id = data.get("thread_id") or None

    if workflow == "email":
        input_data = {"email_input": data.get("email_input") or data}
    elif workflow == "rag":
        question = str(data.get("question") or data.get("message") or "").strip()
        input_data = {"question": question}
    else:
        msg = str(data.get("message") or data.get("question") or "").strip()
        input_data = {"messages": [HumanMessage(content=msg)]}

    return StreamingResponse(
        stream_workflow(workflow, input_data, thread_id=thread_id, is_resume=False),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


async def api_resume(request: Request) -> StreamingResponse:
    data = await request.json()
    tid = str(data.get("thread_id", "")).strip()
    action = str(data.get("action", "reply"))
    value = data.get("value")

    record = THREADS.get(tid)
    if not record:
        async def _err():
            yield f"event: error\ndata: {json.dumps({'message': f'Thread {tid} not found'})}\n\n"
        return StreamingResponse(_err(), media_type="text/event-stream", status_code=404)

    cmd = build_resume_command(record["workflow"], action, value, record.get("pending_interrupt"))
    return StreamingResponse(
        stream_workflow(record["workflow"], cmd, thread_id=tid, is_resume=True),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


async def api_threads(request: Request) -> JSONResponse:
    return JSONResponse({"threads": list_threads()})


async def api_thread_detail(request: Request) -> JSONResponse:
    tid = request.path_params["thread_id"]
    record = THREADS.get(tid)
    if not record:
        return JSONResponse({"error": "thread not found"}, status_code=404)
    return JSONResponse(record)


async def api_search(request: Request) -> JSONResponse:
    data = await request.json()
    query = str(data.get("query", "")).strip()
    if not query:
        return JSONResponse({"error": "query is required"}, status_code=400)
    results = search_web_raw(query, max_results=4)
    return JSONResponse({"query": query, "count": len(results), "results": results})


async def api_rag(request: Request) -> JSONResponse:
    data = await request.json()
    question = str(data.get("question", "")).strip()
    if not question:
        return JSONResponse({"error": "question is required"}, status_code=400)
    try:
        from agents.corrective_rag.graph import graph as rag_graph

        out = rag_graph.invoke({"question": question})
        return JSONResponse(
            {
                "status": out.get("status"),
                "is_grounded": out.get("is_grounded"),
                "answer": extract_text(out.get("answer")),
                "relevant_count": len(out.get("relevant_documents", [])),
            }
        )
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_email(request: Request) -> JSONResponse:
    data = await request.json()
    try:
        from agents.email_agent.graph import graph as email_graph

        out = email_graph.invoke({"email_input": data})
        msgs = out.get("messages", [])
        last_msg = extract_text(getattr(msgs[-1], "content", msgs[-1])) if msgs else None
        return JSONResponse(
            {
                "classification": out.get("classification_decision"),
                "reasoning": out.get("classification_reasoning"),
                "last_message": last_msg,
            }
        )
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_assistant(request: Request) -> JSONResponse:
    data = await request.json()
    message = str(data.get("message", "")).strip()
    if not message:
        return JSONResponse({"error": "message is required"}, status_code=400)
    try:
        assistant_agent = importlib.import_module("agents.101.agent").agent
        out = assistant_agent.invoke({"messages": [{"role": "user", "content": message}]})
        msgs = out.get("messages", [])
        last_msg = extract_text(getattr(msgs[-1], "content", msgs[-1])) if msgs else ""
        return JSONResponse({"response": last_msg})
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_evals(request: Request) -> JSONResponse:
    data = await request.json()
    dry_run = bool(data.get("dry_run", True))
    return JSONResponse(run_evals(dry_run=dry_run))


async def api_memory(request: Request) -> JSONResponse:
    snap = get_memory_snapshot()
    snap["memories"] = snap["email_memories"]
    return JSONResponse(snap)


app = Starlette(
    debug=False,
    routes=[
        Route("/", index),
        Route("/favicon.ico", favicon),
        Route("/brand/{filename}", brand_asset),
        Route("/api/health", api_health),
        Route("/api/status", api_status),
        Route("/api/workflows", api_workflows),
        Route("/api/evals/latest", api_evals_latest),
        Route("/api/stream/{workflow}", api_stream, methods=["POST"]),
        Route("/api/resume", api_resume, methods=["POST"]),
        Route("/api/threads", api_threads),
        Route("/api/threads/{thread_id}", api_thread_detail),
        Route("/api/search", api_search, methods=["POST"]),
        Route("/api/rag", api_rag, methods=["POST"]),
        Route("/api/email", api_email, methods=["POST"]),
        Route("/api/assistant", api_assistant, methods=["POST"]),
        Route("/api/evals", api_evals, methods=["POST"]),
        Route("/api/memory", api_memory),
    ],
)

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    info = get_active_provider_info()
    print(
        f"Starting KRICHVORA AI Workforce Platform on http://{host}:{port} | "
        f"Model: {info['provider']} ({info['model']}) | Retrieval: {info['search_backend']}"
    )
    uvicorn.run(app, host=host, port=port)
