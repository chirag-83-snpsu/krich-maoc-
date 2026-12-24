"""LangGraph® Multi-Agent Automated Hub — Minimalist Editorial Edition.

Full-featured production web application implementing the 'Editorial Cinematic'
UI/UX design system (Instrument Serif + Inter, deep navy-and-white palette,
full-bleed looping art video hero, staggered fade-rise animations, and pill
action buttons) with:
  - All 3 Multi-Agent Teams wired live (Music Store Team, Deep Research Team,
    Deep Agent Studio) + Email Triage & Memory + Self-Corrective RAG + 101 Assistant
  - Real-time Server-Sent Events (SSE) step-by-step Activity Timeline
  - Live Human-in-the-Loop (HITL) Approve / Edit / Reject / Reply controls
  - Persistent thread inspector & cross-agent memory dashboard
  - Automated evaluation runner & free zero-key web search

Run locally:
  .venv\\Scripts\\python.exe app.py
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
from starlette.responses import HTMLResponse, JSONResponse, Response, StreamingResponse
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
LANGGRAPH_JSON = ROOT / "langgraph.json"

INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>LangGraph® — Multi-Agent Editorial Suite</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    :root {
      --navy: #0f172a;
      --muted: hsl(215, 25%, 32%);
      --black: #000000;
      --white: #ffffff;
      --surface: #ffffff;
      --surface-soft: #f8fafc;
      --border: #e2e8f0;
      --border-strong: rgba(15, 23, 42, 0.22);
      --bg-fallback: hsl(201, 100%, 13%);
      --ok-bg: #f0fdf4;
      --ok-ink: #166534;
      --ok-border: #bbf7d0;
      --warn-bg: #fffbeb;
      --warn-ink: #92400e;
      --warn-border: #fde68a;
      --err-bg: #fef2f2;
      --err-ink: #991b1b;
      --err-border: #fecaca;
      --info-bg: #f0f9ff;
      --info-ink: #075985;
      --info-border: #bae6fd;
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }

    body {
      margin: 0;
      font-family: 'Inter', sans-serif;
      font-weight: 400;
      color: var(--navy);
      background: var(--white);
      -webkit-font-smoothing: antialiased;
    }

    /* Entrance Animations */
    @keyframes fade-rise {
      from { opacity: 0; transform: translateY(24px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse-dot {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.45; transform: scale(0.85); }
    }
    .fade-rise { opacity: 0; animation: fade-rise 0.8s ease-out forwards; }
    .delay-0 { animation-delay: 0s; }
    .delay-200 { animation-delay: 0.2s; }
    .delay-400 { animation-delay: 0.4s; }

    /* 3-Column Navigation Bar */
    .nav-shell {
      position: fixed; top: 0; left: 0; right: 0; z-index: 40;
      transition: background-color 0.3s ease, border-color 0.3s ease, backdrop-filter 0.3s ease;
    }
    .nav-shell.scrolled {
      background: rgba(255, 255, 255, 0.88);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid rgba(15, 23, 42, 0.08);
    }
    .nav-inner {
      max-width: 1280px; margin: 0 auto; padding: 24px 32px;
      display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 16px;
    }
    .brand {
      font-family: 'Instrument Serif', serif; font-size: 30px; font-weight: 400;
      line-height: 1; color: var(--navy); text-decoration: none; letter-spacing: -0.5px; justify-self: start;
    }
    .brand sup { font-family: 'Inter', sans-serif; font-size: 11px; font-weight: 500; margin-left: 1px; }
    .nav-links { display: flex; align-items: center; gap: 40px; list-style: none; margin: 0; padding: 0; }
    .nav-links a { font-size: 14px; font-weight: 500; color: var(--navy); text-decoration: none; transition: opacity 0.2s ease; }
    .nav-links a:hover { opacity: 0.62; }
    .nav-cta-wrap { justify-self: end; }

    /* Pill Action Buttons */
    .pill-btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      border: none; border-radius: 9999px; background-color: var(--black); color: var(--white);
      font-family: 'Inter', sans-serif; font-weight: 500; text-decoration: none; cursor: pointer;
      transition: transform 0.2s ease-in-out, opacity 0.2s ease, background-color 0.2s ease;
    }
    .pill-btn:hover:not(:disabled) { transform: scale(1.03); }
    .pill-btn:active:not(:disabled) { transform: scale(0.99); }
    .pill-btn:disabled { opacity: 0.45; cursor: not-allowed; }
    .pill-btn-sm { padding: 10px 24px; font-size: 14px; }
    .pill-btn-xs { padding: 7px 14px; font-size: 12px; }
    .pill-btn-hero { padding: 20px 56px; font-size: 16px; margin-top: 48px; }
    .pill-btn-outline { background: var(--white); color: var(--navy); border: 1px solid var(--border-strong); }
    .pill-btn-outline:hover:not(:disabled) { background: var(--surface-soft); }
    .pill-btn-danger { background: var(--err-bg); color: var(--err-ink); border: 1px solid var(--err-border); }

    /* Full-Bleed Editorial Video Hero */
    .hero {
      position: relative; min-height: 100vh; width: 100%;
      display: flex; align-items: center; justify-content: center;
      overflow: hidden; background-color: var(--bg-fallback);
    }
    .hero-video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; z-index: 0; }
    .hero-overlay {
      position: absolute; inset: 0; z-index: 1;
      background:
        radial-gradient(circle at 50% 48%, rgba(255,255,255,0.74) 0%, rgba(255,255,255,0.44) 48%, rgba(15,23,42,0.2) 100%),
        linear-gradient(180deg, rgba(255,255,255,0.52) 0%, rgba(255,255,255,0.14) 55%, rgba(255,255,255,0.97) 100%);
    }
    .hero-content {
      position: relative; z-index: 2; max-width: 1280px; width: 100%;
      padding: 120px 32px 96px; text-align: center;
      display: flex; flex-direction: column; align-items: center;
    }
    .hero-status { display: inline-flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-bottom: 32px; }
    .status-pill {
      display: inline-flex; align-items: center; gap: 6px; padding: 6px 14px; border-radius: 9999px;
      font-size: 12px; font-weight: 500; background: rgba(255,255,255,0.82);
      border: 1px solid rgba(15,23,42,0.12); color: var(--navy); backdrop-filter: blur(8px);
    }
    .status-pill.ok { background: rgba(240,253,244,0.92); border-color: var(--ok-border); color: var(--ok-ink); }
    .status-pill.warn { background: rgba(255,251,235,0.94); border-color: var(--warn-border); color: var(--warn-ink); }
    .dot-live { width: 7px; height: 7px; border-radius: 9999px; background: #16a34a; animation: pulse-dot 1.8s infinite; }

    .hero h1 {
      font-family: 'Instrument Serif', serif; font-weight: 400; font-size: 80px;
      line-height: 0.95; letter-spacing: -2.46px; color: var(--navy);
      margin: 0 0 28px; max-width: 1020px;
    }
    .hero h1 em {
      font-style: normal; color: var(--black);
      text-decoration: underline; text-decoration-thickness: 1.5px;
      text-underline-offset: 8px; text-decoration-color: rgba(15,23,42,0.28);
    }
    .hero p {
      font-size: 18px; font-weight: 400; line-height: 1.625;
      color: var(--muted); max-width: 670px; margin: 0 auto;
    }

    /* Editorial Sections */
    .section { max-width: 1280px; margin: 0 auto; padding: 84px 32px; border-top: 1px solid var(--border); }
    .section:first-of-type { border-top: none; }
    .section-header {
      display: flex; justify-content: space-between; align-items: flex-end;
      flex-wrap: wrap; gap: 16px; margin-bottom: 36px;
    }
    .eyebrow {
      font-size: 11px; font-weight: 600; text-transform: uppercase;
      letter-spacing: 0.14em; color: var(--muted); margin-bottom: 8px;
    }
    .section-title {
      font-family: 'Instrument Serif', serif; font-size: 48px; font-weight: 400;
      line-height: 1; letter-spacing: -1.4px; color: var(--navy); margin: 0;
    }
    .section-sub { font-size: 15px; line-height: 1.6; color: var(--muted); max-width: 520px; margin: 0; }

    /* Multi-Agent Studio Tabs */
    .team-tabs { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 24px; }
    .tab-btn {
      border: 1px solid var(--border); background: var(--white); color: var(--navy);
      padding: 10px 18px; border-radius: 9999px; font-size: 13px; font-weight: 500;
      cursor: pointer; transition: all 0.2s ease; display: inline-flex; align-items: center; gap: 7px;
    }
    .tab-btn:hover { border-color: rgba(15,23,42,0.35); background: var(--surface-soft); }
    .tab-btn.active { background: var(--black); color: var(--white); border-color: var(--black); }
    .tab-badge {
      font-size: 10px; text-transform: uppercase; letter-spacing: 0.08em;
      padding: 2px 7px; border-radius: 9999px; background: rgba(15,23,42,0.07); color: var(--muted);
    }
    .tab-btn.active .tab-badge { background: rgba(255,255,255,0.2); color: var(--white); }

    /* Pipeline Strip */
    .pipeline-strip {
      display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
      padding: 14px 18px; background: var(--surface-soft); border: 1px solid var(--border);
      border-radius: 14px; margin-bottom: 24px;
    }
    .pipe-node {
      padding: 5px 12px; border-radius: 9999px; font-size: 12px; font-weight: 500;
      background: var(--white); border: 1px solid var(--border); color: var(--muted);
      transition: all 0.25s ease;
    }
    .pipe-node.active { background: var(--black); color: var(--white); border-color: var(--black); }
    .pipe-node.done { background: var(--ok-bg); color: var(--ok-ink); border-color: var(--ok-border); }
    .pipe-node.paused { background: var(--warn-bg); color: var(--warn-ink); border-color: var(--warn-border); }
    .pipe-arrow { color: #94a3b8; font-size: 13px; }

    /* Composer Card */
    .composer {
      background: var(--surface-soft); border: 1px solid var(--border);
      border-radius: 20px; padding: 26px 28px; margin-bottom: 24px;
    }
    .composer-head { display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 12px; margin-bottom: 14px; }
    .composer h3 {
      font-family: 'Instrument Serif', serif; font-size: 32px; font-weight: 400;
      letter-spacing: -0.6px; margin: 0 0 4px; color: var(--navy);
    }
    .composer-desc { font-size: 14px; color: var(--muted); margin: 0; }
    .presets { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0 16px; }
    .preset-chip {
      font-size: 12px; padding: 6px 12px; border-radius: 9999px; background: var(--white);
      border: 1px solid var(--border); color: var(--navy); cursor: pointer; transition: border-color 0.2s ease;
    }
    .preset-chip:hover { border-color: var(--navy); }
    .field-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin-bottom: 12px; }
    .field-label {
      display: block; font-size: 11px; font-weight: 600; letter-spacing: 0.06em;
      text-transform: uppercase; color: var(--muted); margin-bottom: 6px;
    }
    input, textarea {
      width: 100%; background: var(--white); color: var(--navy);
      border: 1px solid var(--border); border-radius: 12px; padding: 11px 14px;
      font-family: 'Inter', sans-serif; font-size: 14px; line-height: 1.5;
      transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    input:focus, textarea:focus { outline: none; border-color: var(--navy); box-shadow: 0 0 0 3px rgba(15,23,42,0.08); }
    textarea { min-height: 82px; resize: vertical; }
    .composer-actions { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; margin-top: 14px; }
    .run-meta { font-size: 12px; color: var(--muted); display: flex; align-items: center; gap: 10px; }

    /* Live 2-Column Activity View */
    .studio-grid { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 22px; align-items: start; }
    .card-box {
      background: var(--white); border: 1px solid var(--border); border-radius: 20px; padding: 24px;
      min-height: 360px; display: flex; flex-direction: column;
    }
    .card-box-head {
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
      padding-bottom: 14px; margin-bottom: 16px; border-bottom: 1px solid var(--border);
    }
    .card-box h4 {
      font-family: 'Instrument Serif', serif; font-size: 26px; font-weight: 400; margin: 0; color: var(--navy);
    }

    /* Timeline */
    .timeline { display: flex; flex-direction: column; gap: 12px; max-height: 540px; overflow-y: auto; padding-right: 4px; }
    .timeline-empty { color: var(--muted); font-size: 14px; padding: 36px 12px; text-align: center; line-height: 1.6; }
    .step-item {
      border: 1px solid var(--border); border-left: 3px solid var(--navy);
      border-radius: 12px; padding: 12px 14px; background: var(--surface-soft);
      animation: fade-rise 0.35s ease-out both;
    }
    .step-item.kind-handoff { border-left-color: #0284c7; background: var(--info-bg); }
    .step-item.kind-router { border-left-color: #4f46e5; }
    .step-item.kind-memory { border-left-color: #16a34a; background: var(--ok-bg); }
    .step-item.kind-hitl { border-left-color: #d97706; background: var(--warn-bg); }
    .step-item.kind-tool { border-left-color: #475569; }
    .step-item.kind-grader { border-left-color: #0d9488; }
    .step-item.kind-output { border-left-color: #000000; background: var(--white); }
    .step-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 4px; }
    .step-title { font-size: 13px; font-weight: 600; color: var(--navy); }
    .step-time { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--muted); }
    .step-role { font-size: 11px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.06em; color: var(--muted); margin-bottom: 6px; }
    .step-detail {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px;
      line-height: 1.5; color: var(--navy); white-space: pre-wrap; word-break: break-word; margin: 0;
    }

    /* Human-in-the-Loop Approval Panel */
    .hitl-panel {
      display: none; margin-bottom: 16px; border: 1px solid var(--warn-border);
      background: var(--warn-bg); border-radius: 14px; padding: 16px 18px;
      animation: fade-rise 0.35s ease-out both;
    }
    .hitl-panel.visible { display: block; }
    .hitl-title { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--warn-ink); margin-bottom: 6px; }
    .hitl-prompt {
      font-size: 13px; line-height: 1.55; color: var(--navy); white-space: pre-wrap;
      background: rgba(255,255,255,0.75); border: 1px solid var(--warn-border);
      border-radius: 10px; padding: 10px 12px; margin-bottom: 12px; max-height: 200px; overflow: auto;
    }
    .hitl-btns { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }

    /* Output Viewer */
    .output-body {
      flex: 1; font-size: 14px; line-height: 1.65; color: var(--navy);
      white-space: pre-wrap; word-break: break-word; overflow-y: auto; max-height: 460px;
      background: var(--surface-soft); border: 1px solid var(--border); border-radius: 12px; padding: 16px;
    }
    .output-body h1, .output-body h2, .output-body h3 {
      font-family: 'Instrument Serif', serif; font-weight: 400; margin: 14px 0 6px; line-height: 1.1;
    }
    .output-body a { color: #0369a1; }

    /* Recent Threads */
    .threads-bar { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; }
    .thread-chip {
      border: 1px solid var(--border); background: var(--white); color: var(--navy);
      border-radius: 10px; padding: 7px 12px; font-size: 12px; cursor: pointer;
      display: inline-flex; align-items: center; gap: 6px;
    }
    .thread-chip:hover { border-color: var(--navy); }
    .thread-chip .t-status { width: 7px; height: 7px; border-radius: 9999px; background: #16a34a; }
    .thread-chip .t-status.interrupted { background: #d97706; }
    .thread-chip .t-status.error { background: #dc2626; }

    /* Registry & Aux Cards */
    .workspace-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px; }
    .panel {
      background: var(--surface-soft); border: 1px solid var(--border);
      border-radius: 20px; padding: 28px; display: flex; flex-direction: column; gap: 12px;
    }
    .panel h3 { font-family: 'Instrument Serif', serif; font-size: 30px; font-weight: 400; margin: 0; color: var(--navy); }
    .panel p { margin: 0; font-size: 14px; line-height: 1.6; color: var(--muted); }
    pre.code-out {
      margin: 4px 0 0; background: var(--white); color: var(--navy);
      border: 1px solid var(--border); border-radius: 12px; padding: 14px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px;
      line-height: 1.5; overflow: auto; max-height: 240px; white-space: pre-wrap;
    }
    .graphs-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px; list-style: none; margin: 0; padding: 0; }
    .graph-item {
      border: 1px solid var(--border); border-radius: 16px; padding: 18px 20px; background: var(--white);
      transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    }
    .graph-item:hover { transform: translateY(-2px); border-color: rgba(15,23,42,0.28); box-shadow: 0 12px 30px rgba(15,23,42,0.05); }
    .graph-item-name { font-family: 'Instrument Serif', serif; font-size: 24px; line-height: 1.15; margin: 0 0 6px; color: var(--navy); }
    .graph-item-path { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--muted); word-break: break-word; }

    footer { border-top: 1px solid var(--border); padding: 40px 32px; text-align: center; color: var(--muted); font-size: 13px; }
    footer strong { font-family: 'Instrument Serif', serif; font-size: 20px; font-weight: 400; color: var(--navy); margin-right: 8px; }

    @media (max-width: 960px) {
      .studio-grid, .workspace-grid, .field-grid { grid-template-columns: 1fr; }
      .nav-links { display: none; }
      .nav-inner { grid-template-columns: 1fr auto; }
    }
    @media (max-width: 640px) {
      .nav-inner { padding: 18px 20px; }
      .hero-content { padding: 108px 20px 72px; }
      .hero h1 { font-size: 48px; letter-spacing: -1.4px; }
      .hero p { font-size: 16px; }
      .section { padding: 64px 20px; }
      .section-title { font-size: 38px; }
      .composer, .card-box, .panel { padding: 20px; }
    }
  </style>
</head>
<body>
  <!-- Navigation Bar -->
  <header class="nav-shell" id="nav-shell">
    <nav class="nav-inner">
      <a href="#" class="brand">LangGraph<sup>®</sup></a>
      <ul class="nav-links">
        <li><a href="#studio">Live Studio</a></li>
        <li><a href="#agents">Teams</a></li>
        <li><a href="#evaluations">Evaluations</a></li>
        <li><a href="#memory">Memory</a></li>
      </ul>
      <div class="nav-cta-wrap">
        <a href="#studio" class="pill-btn pill-btn-sm">Launch Studio</a>
      </div>
    </nav>
  </header>

  <!-- Full-Bleed Editorial Cinematic Hero -->
  <section class="hero">
    <video
      class="hero-video"
      src="https://designerstephen.github.io/public-assets/videos/serene-art-hero.mp4"
      autoplay muted loop playsinline aria-hidden="true"
    ></video>
    <div class="hero-overlay"></div>
    <div class="hero-content">
      <div class="hero-status fade-rise delay-0" id="status-badges">
        <span class="status-pill"><span class="dot-live"></span> Initializing multi-agent runtime…</span>
      </div>
      <h1 class="fade-rise delay-0">
        Orchestrate <em>autonomous</em> agent teams in real time
      </h1>
      <p class="fade-rise delay-200">
        Watch specialized AI teams plan, delegate, verify facts, recall memory, and pause
        for human approval—streamed step by step over free AI models and zero-key search.
      </p>
      <a href="#studio" class="pill-btn pill-btn-hero fade-rise delay-400">
        Open the live studio
      </a>
    </div>
  </section>

  <!-- Interactive Multi-Agent Command Studio -->
  <section class="section" id="studio">
    <div class="section-header">
      <div>
        <div class="eyebrow">Multi-Agent Command Center</div>
        <h2 class="section-title">Live streaming orchestration</h2>
      </div>
      <p class="section-sub">
        Select any team to watch sub-agent handoffs, tool calls, memory updates, and
        human-in-the-loop approvals unfold live.
      </p>
    </div>

    <!-- Team Selector Tabs -->
    <div class="team-tabs" id="team-tabs">
      <button class="tab-btn active" data-wf="music_store" onclick="selectWorkflow('music_store')">
        Music Store Team <span class="tab-badge">Multi-Agent</span>
      </button>
      <button class="tab-btn" data-wf="research" onclick="selectWorkflow('research')">
        Deep Research Team <span class="tab-badge">Parallel</span>
      </button>
      <button class="tab-btn" data-wf="deep_agent" onclick="selectWorkflow('deep_agent')">
        Deep Agent Studio <span class="tab-badge">Skills + HITL</span>
      </button>
      <button class="tab-btn" data-wf="email" onclick="selectWorkflow('email')">
        Email Triage Team <span class="tab-badge">Memory + HITL</span>
      </button>
      <button class="tab-btn" data-wf="rag" onclick="selectWorkflow('rag')">
        Self-Corrective RAG <span class="tab-badge">Verified</span>
      </button>
      <button class="tab-btn" data-wf="assistant" onclick="selectWorkflow('assistant')">
        101 Assistant <span class="tab-badge">Tools</span>
      </button>
    </div>

    <!-- Pipeline Progress Strip -->
    <div class="pipeline-strip" id="pipeline-strip"></div>

    <!-- Composer -->
    <div class="composer">
      <div class="composer-head">
        <div>
          <h3 id="wf-title">Music Store Support Team</h3>
          <p class="composer-desc" id="wf-desc">Account verification → Memory recall → Supervisor routes to Catalog & Invoice specialists → Memory update.</p>
        </div>
        <span class="status-pill" id="stream-badge">Idle</span>
      </div>

      <div class="presets" id="preset-chips"></div>

      <!-- Dynamic Inputs -->
      <div id="input-standard">
        <label class="field-label" for="wf-prompt" id="wf-prompt-label">Message / Task</label>
        <textarea id="wf-prompt" placeholder="Describe what the multi-agent team should do..."></textarea>
      </div>

      <div id="input-email" style="display:none;">
        <div class="field-grid">
          <div>
            <label class="field-label" for="em-author">From</label>
            <input id="em-author" value="alice@company.com" />
          </div>
          <div>
            <label class="field-label" for="em-subject">Subject</label>
            <input id="em-subject" value="Can we meet tomorrow at 2 PM?" />
          </div>
        </div>
        <label class="field-label" for="em-body">Email Thread</label>
        <textarea id="em-body">Hi, are you free tomorrow at 2 PM for a 30-minute API review?</textarea>
      </div>

      <div class="composer-actions">
        <div style="display:flex;gap:10px;flex-wrap:wrap;">
          <button class="pill-btn pill-btn-sm" id="run-btn" onclick="startWorkflow()">Run Multi-Agent Flow</button>
          <button class="pill-btn pill-btn-sm pill-btn-outline" onclick="clearStudio()">Reset Thread</button>
        </div>
        <div class="run-meta">
          <span id="thread-label">Thread: new session</span>
          <span id="timer-label"></span>
        </div>
      </div>
    </div>

    <!-- Live Timeline + Output & HITL Controls -->
    <div class="studio-grid">
      <div class="card-box">
        <div class="card-box-head">
          <h4>Live Activity Timeline</h4>
          <span class="status-pill" id="step-counter">0 steps</span>
        </div>
        <div class="timeline" id="timeline">
          <div class="timeline-empty">
            Pick a preset or enter a task above and click <b>Run Multi-Agent Flow</b>.<br/>
            Every node transition, handoff, tool call, and memory update streams here live.
          </div>
        </div>
      </div>

      <div class="card-box">
        <div class="card-box-head">
          <h4>Agent Output &amp; Approval</h4>
          <button class="pill-btn pill-btn-xs pill-btn-outline" onclick="copyOutput()">Copy</button>
        </div>

        <!-- Human-in-the-Loop Approval Gate -->
        <div class="hitl-panel" id="hitl-panel">
          <div class="hitl-title">Paused — Human Approval Required</div>
          <div class="hitl-prompt" id="hitl-prompt"></div>
          <label class="field-label" for="hitl-input">Your reply / edited JSON or content</label>
          <textarea id="hitl-input" placeholder="Enter your answer, edited content, or rejection note..."></textarea>
          <div class="hitl-btns" id="hitl-btns"></div>
        </div>

        <div class="output-body" id="output-body">No output yet. Run any team to see synthesized results here.</div>
      </div>
    </div>

    <!-- Recent Session Threads -->
    <div class="threads-bar" id="threads-bar"></div>
  </section>

  <!-- Registered Graphs Directory -->
  <section class="section" id="agents">
    <div class="section-header">
      <div>
        <div class="eyebrow">Architecture Registry</div>
        <h2 class="section-title">Ten orchestrated graphs</h2>
      </div>
      <p class="section-sub">
        All diagrams from <code>langgraph-101/images</code> compiled and served through
        both this studio and <code>langgraph dev</code>.
      </p>
    </div>
    <ul class="graphs-grid" id="graph-list"></ul>
  </section>

  <!-- Search, Evaluations & Memory -->
  <section class="section" id="evaluations">
    <div class="section-header">
      <div>
        <div class="eyebrow">Tools &amp; Quality Assurance</div>
        <h2 class="section-title">Search, evaluations &amp; memory</h2>
      </div>
      <p class="section-sub">
        Zero-key retrieval, automated experiment scoring saved to <code>eval_results.json</code>,
        and live cross-agent memory stores.
      </p>
    </div>

    <div class="workspace-grid">
      <article class="panel">
        <div class="eyebrow">Zero-Key Retrieval</div>
        <h3>Free Web Search</h3>
        <p>DuckDuckGo HTML + Instant Answer + docs + Wikipedia fallback (auto-upgrades to Tavily if keyed).</p>
        <input id="search-q" value="LangGraph multi-agent workflows" placeholder="Search the web..." />
        <div><button class="pill-btn pill-btn-sm" onclick="runQuickSearch()">Search Now</button></div>
        <pre class="code-out" id="search-out">Ready.</pre>
      </article>

      <article class="panel">
        <div class="eyebrow">Automated Pipeline</div>
        <h3>Experiment Evaluations</h3>
        <p>Validate graph wiring offline or run live Gemini scoring across Email Triage &amp; Corrective RAG.</p>
        <div style="display:flex;gap:10px;flex-wrap:wrap;">
          <button class="pill-btn pill-btn-sm" onclick="runEval(true)">Dry-Run Check</button>
          <button class="pill-btn pill-btn-sm pill-btn-outline" onclick="runEval(false)">Run Live Evals</button>
        </div>
        <pre class="code-out" id="eval-out">Ready.</pre>
      </article>
    </div>

    <article class="panel" id="memory" style="margin-top:22px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
        <div>
          <div class="eyebrow">Persistent Cross-Thread Store</div>
          <h3>Saved Multi-Agent Memory</h3>
          <p>Email JSON notes, Music Store customer preference profiles, and Deep Agent <code>/memories/</code> store entries.</p>
        </div>
        <button class="pill-btn pill-btn-sm pill-btn-outline" onclick="loadMemory()">Refresh Memory</button>
      </div>
      <pre class="code-out" id="mem-out">No memories saved yet.</pre>
    </article>
  </section>

  <footer>
    <strong>LangGraph®</strong> Multi-Agent Editorial Suite · Powered by Free AI Models &amp; Zero-Key Search
  </footer>

  <script>
    let WORKFLOWS = {};
    let activeWf = 'music_store';
    let currentThreadId = null;
    let pendingInterrupt = null;
    let isRunning = false;
    let stepCount = 0;

    const PRESETS = {
      music_store: [
        { label: 'Verified Customer #1 (Full Team)', text: 'Hi, my customer ID is 1. Show my most recent invoice and recommend rock albums by AC/DC. I love classic rock.' },
        { label: 'Demo Verification HITL Gate', text: 'I want to check my past invoices and get jazz recommendations.' },
        { label: 'Catalog Query (Queen)', text: 'Customer email is luisg@embraer.com.br. What albums do you have by Queen?' },
      ],
      research: [
        { label: 'LangGraph Multi-Agent Brief', text: 'Research what LangGraph is used for, its core components, and multi-agent patterns. Write a concise structured report with sources.' },
        { label: 'Vague Prompt (Triggers Clarifier HITL)', text: 'Compare the best AI agent frameworks.' },
      ],
      deep_agent: [
        { label: 'LinkedIn Post (Skill + Write HITL)', text: 'Use the linkedin-post skill to write a sharp LinkedIn post about why context engineering beats giant prompts in AI agents. Save it to /final_report.md.' },
        { label: 'Twitter/X Thread Skill', text: 'Use the twitter-post skill to draft a 4-tweet thread explaining multi-agent supervisor architectures.' },
      ],
      email: [
        { label: 'Meeting Request (Respond + Memory)', author: 'alice@company.com', subject: 'Can we meet tomorrow at 2 PM?', body: 'Hi, are you free tomorrow at 2 PM for a 30-minute API review?' },
        { label: 'HR Reminder (Triggers Notify HITL)', author: 'hr@company.com', subject: 'Reminder: Benefits enrollment closes Friday', body: 'FYI, please review your benefits portal before Friday 5 PM.' },
        { label: 'Promo Spam (Ignore)', author: 'deals@promo.example', subject: '50% OFF limited flash sale!', body: 'Click now for huge discounts.' },
      ],
      rag: [
        { label: 'Grounded LangGraph Query', text: 'What is LangGraph used for?' },
        { label: 'Deep Agents Query', text: 'What features does Deep Agents provide?' },
      ],
      assistant: [
        { label: 'Tokyo Weather + Sci-Fi', text: 'What is the weather in Tokyo (35.6762, 139.6503) and recommend a sci-fi movie for Alice?' },
        { label: 'London Weather + Comedy', text: 'Check London weather (51.5074, -0.1278) and suggest a comedy for Bob.' },
      ],
    };

    window.addEventListener('scroll', () => {
      document.getElementById('nav-shell').classList.toggle('scrolled', window.scrollY > 40);
    }, { passive: true });

    const esc = (s) => String(s || '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

    function renderMarkdownLite(raw) {
      let html = esc(raw || '');
      html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>');
      html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>');
      html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>');
      html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
      html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
      html = html.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
      return html;
    }

    async function loadStatus() {
      const r = await fetch('/api/status').then(x => x.json());
      WORKFLOWS = r.workflows || {};
      const cls = r.provider.provider === 'unconfigured' ? 'warn' : 'ok';
      document.getElementById('status-badges').innerHTML =
        `<span class="status-pill ${cls}"><span class="dot-live"></span> LLM · ${r.provider.provider} (${r.provider.model})</span>` +
        `<span class="status-pill ok">Search · ${r.provider.search_backend}</span>` +
        `<span class="status-pill">10 Graphs · Live SSE + HITL</span>`;
      document.getElementById('graph-list').innerHTML = Object.entries(r.graphs)
        .map(([name, path]) => `
          <li class="graph-item">
            <div class="graph-item-name">${esc(name)}</div>
            <div class="graph-item-path">${esc(path)}</div>
          </li>
        `).join('');
      selectWorkflow(activeWf);
      refreshThreads();
    }

    function renderPipeline(wf, activeNode = '', status = '') {
      const meta = WORKFLOWS[wf];
      const strip = document.getElementById('pipeline-strip');
      if (!meta || !meta.pipeline) { strip.innerHTML = ''; return; }
      strip.innerHTML = meta.pipeline.map((stage, i) => {
        const match = activeNode && stage.toLowerCase().includes(activeNode.toLowerCase().split('_')[0]);
        let cls = 'pipe-node';
        if (match && status === 'paused') cls += ' paused';
        else if (match) cls += ' done';
        return `<span class="${cls}">${esc(stage)}</span>` + (i < meta.pipeline.length - 1 ? `<span class="pipe-arrow">→</span>` : '');
      }).join('');
    }

    function selectWorkflow(wf) {
      activeWf = wf;
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b.dataset.wf === wf));
      const meta = WORKFLOWS[wf] || {};
      document.getElementById('wf-title').textContent = meta.label || wf;
      document.getElementById('wf-desc').textContent = meta.description || '';
      renderPipeline(wf);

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

    function clearStudio() {
      currentThreadId = null;
      stepCount = 0;
      pendingInterrupt = null;
      document.getElementById('thread-label').textContent = 'Thread: new session';
      document.getElementById('timer-label').textContent = '';
      document.getElementById('step-counter').textContent = '0 steps';
      document.getElementById('stream-badge').textContent = 'Idle';
      document.getElementById('stream-badge').className = 'status-pill';
      document.getElementById('timeline').innerHTML = '<div class="timeline-empty">Ready for a new multi-agent run.</div>';
      document.getElementById('output-body').textContent = 'No output yet.';
      hideHitl();
    }

    function setRunning(flag, label = 'Streaming…', pillCls = 'status-pill ok') {
      isRunning = flag;
      document.getElementById('run-btn').disabled = flag;
      const badge = document.getElementById('stream-badge');
      badge.textContent = label;
      badge.className = pillCls;
    }

    function appendStep(step) {
      const tl = document.getElementById('timeline');
      if (stepCount === 0) tl.innerHTML = '';
      stepCount += 1;
      document.getElementById('step-counter').textContent = `${stepCount} step${stepCount === 1 ? '' : 's'}`;
      const div = document.createElement('div');
      div.className = `step-item kind-${step.kind || 'agent'}`;
      div.innerHTML = `
        <div class="step-top">
          <span class="step-title">${esc(step.title)}</span>
          <span class="step-time">${step.elapsed_ms != null ? step.elapsed_ms + ' ms' : ''}</span>
        </div>
        <div class="step-role">${esc(step.agent_role)}</div>
        <pre class="step-detail">${esc(step.detail)}</pre>
      `;
      tl.appendChild(div);
      tl.scrollTop = tl.scrollHeight;
      renderPipeline(activeWf, step.node, step.status);
    }

    function showHitl(intr) {
      pendingInterrupt = intr;
      const panel = document.getElementById('hitl-panel');
      document.getElementById('hitl-prompt').textContent = intr.prompt || 'Approval required to continue.';
      const input = document.getElementById('hitl-input');
      if (intr.action_requests && intr.action_requests[0] && intr.action_requests[0].args) {
        input.value = JSON.stringify(intr.action_requests[0].args, null, 2);
      } else {
        input.value = '';
      }
      const btns = document.getElementById('hitl-btns');
      if (intr.hitl_mode === 'decision') {
        btns.innerHTML = `
          <button class="pill-btn pill-btn-sm" onclick="resumeHitl('approve')">Approve Action</button>
          <button class="pill-btn pill-btn-sm pill-btn-outline" onclick="resumeHitl('edit')">Edit &amp; Execute</button>
          <button class="pill-btn pill-btn-sm pill-btn-danger" onclick="resumeHitl('reject')">Reject</button>
        `;
      } else {
        btns.innerHTML = `
          <button class="pill-btn pill-btn-sm" onclick="resumeHitl('reply')">Send Reply &amp; Continue</button>
          <button class="pill-btn pill-btn-sm pill-btn-outline" onclick="resumeHitl('skip')">Skip / Close</button>
        `;
      }
      panel.classList.add('visible');
      setRunning(false, 'Paused — HITL', 'status-pill warn');
    }

    function hideHitl() {
      pendingInterrupt = null;
      document.getElementById('hitl-panel').classList.remove('visible');
    }

    async function consumeSSE(url, payload) {
      setRunning(true, 'Streaming…', 'status-pill ok');
      try {
        const resp = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        if (!resp.ok || !resp.body) {
          throw new Error(`HTTP ${resp.status}: ${await resp.text()}`);
        }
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
            let ev = 'message';
            let dataStr = '';
            for (const line of frame.split('\n')) {
              if (line.startsWith('event:')) ev = line.slice(6).trim();
              else if (line.startsWith('data:')) dataStr += line.slice(5).trim();
            }
            if (!dataStr) continue;
            let data;
            try { data = JSON.parse(dataStr); } catch { continue; }
            handleSSEEvent(ev, data);
          }
        }
      } catch (err) {
        appendStep({ title: 'Stream Error', agent_role: 'System', kind: 'hitl', detail: String(err), status: 'paused' });
        setRunning(false, 'Error', 'status-pill warn');
      } finally {
        refreshThreads();
        loadMemory();
      }
    }

    function handleSSEEvent(ev, data) {
      if (ev === 'start') {
        currentThreadId = data.thread_id;
        document.getElementById('thread-label').textContent = `Thread: ${currentThreadId}`;
        if (!data.is_resume) {
          stepCount = 0;
          document.getElementById('timeline').innerHTML = '';
          document.getElementById('output-body').textContent = 'Agents are collaborating…';
          hideHitl();
        }
      } else if (ev === 'step') {
        appendStep(data);
      } else if (ev === 'output') {
        document.getElementById('output-body').innerHTML = renderMarkdownLite(data.text || '');
      } else if (ev === 'interrupt') {
        showHitl(data);
      } else if (ev === 'error') {
        appendStep({ title: 'Agent Error', agent_role: 'Runtime', kind: 'hitl', detail: data.message, status: 'paused' });
        setRunning(false, 'Error', 'status-pill warn');
      } else if (ev === 'done') {
        document.getElementById('timer-label').textContent = `${data.total_ms} ms total`;
        if (data.final_output) {
          document.getElementById('output-body').innerHTML = renderMarkdownLite(data.final_output);
        }
        if (data.status === 'interrupted') {
          setRunning(false, 'Paused — HITL', 'status-pill warn');
        } else {
          setRunning(false, 'Completed', 'status-pill ok');
        }
      }
    }

    async function startWorkflow() {
      if (isRunning) return;
      let payload = { thread_id: null };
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
      const val = document.getElementById('hitl-input').value;
      hideHitl();
      await consumeSSE('/api/resume', { thread_id: currentThreadId, action, value: val });
    }

    async function refreshThreads() {
      const r = await fetch('/api/threads').then(x => x.json());
      const bar = document.getElementById('threads-bar');
      if (!r.threads || !r.threads.length) { bar.innerHTML = ''; return; }
      bar.innerHTML = r.threads.map(t => `
        <button class="thread-chip" onclick="openThread('${esc(t.thread_id)}')">
          <span class="t-status ${esc(t.status)}"></span>
          ${esc(t.label)} · ${t.steps_count} steps${t.has_interrupt ? ' (HITL)' : ''}
        </button>
      `).join('');
    }

    async function openThread(tid) {
      const t = await fetch(`/api/threads/${encodeURIComponent(tid)}`).then(x => x.json());
      if (t.error) return;
      selectWorkflow(t.workflow);
      currentThreadId = t.thread_id;
      document.getElementById('thread-label').textContent = `Thread: ${tid}`;
      stepCount = 0;
      document.getElementById('timeline').innerHTML = '';
      (t.steps || []).forEach(appendStep);
      document.getElementById('output-body').innerHTML = renderMarkdownLite(t.final_output || 'No output recorded.');
      if (t.pending_interrupt) showHitl(t.pending_interrupt);
      else hideHitl();
    }

    function copyOutput() {
      const txt = document.getElementById('output-body').innerText || '';
      navigator.clipboard?.writeText(txt);
    }

    async function runQuickSearch() {
      const el = document.getElementById('search-out');
      el.textContent = 'Searching…';
      const r = await fetch('/api/search', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: document.getElementById('search-q').value }),
      }).then(x => x.json());
      el.textContent = JSON.stringify(r, null, 2);
    }

    async function runEval(dry) {
      const el = document.getElementById('eval-out');
      el.textContent = dry ? 'Running offline check…' : 'Running live Gemini evaluations…';
      const r = await fetch('/api/evals', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ dry_run: dry }),
      }).then(x => x.json());
      el.textContent = JSON.stringify(r, null, 2);
    }

    async function loadMemory() {
      const r = await fetch('/api/memory').then(x => x.json());
      document.getElementById('mem-out').textContent = JSON.stringify(r, null, 2);
    }

    loadStatus();
    loadMemory();
  </script>
</body>
</html>
"""


async def favicon(request: Request) -> Response:
    return Response(status_code=204)


async def index(request: Request) -> HTMLResponse:
    return HTMLResponse(INDEX_HTML)


async def api_health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "provider": get_active_provider_info()["provider"]})


async def api_status(request: Request) -> JSONResponse:
    graphs = {}
    if LANGGRAPH_JSON.exists():
        graphs = json.loads(LANGGRAPH_JSON.read_text(encoding="utf-8")).get("graphs", {})
    return JSONResponse(
        {
            "ok": True,
            "provider": get_active_provider_info(),
            "graphs": graphs,
            "workflows": WORKFLOW_META,
        }
    )


async def api_workflows(request: Request) -> JSONResponse:
    return JSONResponse({"workflows": WORKFLOW_META})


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
    # Preserve legacy `memories` key alongside structured cross-agent stores
    snap["memories"] = snap["email_memories"]
    return JSONResponse(snap)


app = Starlette(
    debug=False,
    routes=[
        Route("/", index),
        Route("/favicon.ico", favicon),
        Route("/api/health", api_health),
        Route("/api/status", api_status),
        Route("/api/workflows", api_workflows),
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
        f"Starting LangGraph® Multi-Agent Hub on http://{host}:{port} | "
        f"LLM: {info['provider']} ({info['model']}) | Search: {info['search_backend']}"
    )
    uvicorn.run(app, host=host, port=port)
