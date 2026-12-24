"""LangGraph® Multi-Agent Automated Hub — Full 3D Neon Tubes Dark Glass UI.

Unifies the ENTIRE web application under the interactive 3D Neon Tubes cursor
experience (`threejs-components@0.0.19/build/cursors/tubes1.min.js`):
  - Full-viewport fixed 3D WebGL Tubes canvas behind EVERY section
  - Click anywhere on empty space (or press Shift Colors) to randomize neon
    tube & light colors AND dynamically re-tint CSS accents app-wide
  - Obsidian glassmorphic styling across Hero, Live Studio Workbench, Timeline,
    HITL Approval Sheet, Architecture Directory, Search, Evaluations & Memory
  - Animated CSS aurora fallback if CDN/WebGL is unavailable offline
  - Complete SSE streaming & Approve / Edit / Reject / Reply / Skip engine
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
EVAL_RESULTS_FILE = ROOT / "eval_results.json"

INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>LangGraph® — 3D Multi-Agent Studio</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #03050a;
      --neon-1: #f967fb;
      --neon-2: #53bc28;
      --neon-3: #6958d5;
      --neon-1-soft: rgba(249, 103, 251, 0.22);
      --neon-2-soft: rgba(83, 188, 40, 0.18);
      --neon-3-soft: rgba(105, 88, 213, 0.24);
      --glass: rgba(9, 13, 22, 0.62);
      --glass-strong: rgba(8, 11, 20, 0.78);
      --glass-soft: rgba(255, 255, 255, 0.05);
      --glass-hover: rgba(255, 255, 255, 0.1);
      --border: rgba(255, 255, 255, 0.12);
      --border-strong: rgba(255, 255, 255, 0.26);
      --text: #f8fafc;
      --text-muted: rgba(241, 245, 249, 0.74);
      --text-subtle: rgba(203, 213, 225, 0.56);
      --ok: #86efac;
      --ok-bg: rgba(22, 163, 74, 0.18);
      --ok-border: rgba(134, 239, 172, 0.35);
      --warn: #fde68a;
      --warn-bg: rgba(217, 119, 6, 0.2);
      --warn-border: rgba(253, 230, 138, 0.4);
      --info: #7dd3fc;
      --info-bg: rgba(2, 132, 199, 0.2);
      --info-border: rgba(125, 211, 252, 0.38);
      --err: #fca5a5;
      --err-bg: rgba(220, 38, 38, 0.2);
      --err-border: rgba(252, 165, 165, 0.38);
      --radius-lg: 20px;
      --radius-md: 12px;
    }

    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; color-scheme: dark; }

    /* Sleek Dark Scrollbars */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: rgba(255, 255, 255, 0.03); }
    ::-webkit-scrollbar-thumb { background: rgba(255, 255, 255, 0.18); border-radius: 9999px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(255, 255, 255, 0.32); }

    body {
      margin: 0;
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      color: var(--text);
      background-color: var(--bg);
      -webkit-font-smoothing: antialiased;
      min-height: 100vh;
      overflow-x: hidden;
    }

    /* Fixed Full-Application 3D Tubes Canvas + Offline Aurora Fallback */
    @keyframes tubes-aurora {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }
    .tubes-backdrop {
      position: fixed; inset: 0; z-index: 0; overflow: hidden;
      background-color: var(--bg);
      background-image:
        radial-gradient(ellipse 58% 52% at 20% 28%, var(--neon-1-soft), transparent 70%),
        radial-gradient(ellipse 55% 48% at 82% 70%, var(--neon-2-soft), transparent 70%),
        radial-gradient(ellipse 52% 48% at 50% 50%, var(--neon-3-soft), transparent 72%);
      background-size: 160% 160%;
      animation: tubes-aurora 16s ease-in-out infinite;
    }
    .tubes-canvas {
      position: absolute; inset: 0; width: 100%; height: 100%;
      display: block; touch-action: none;
    }
    .tubes-scrim {
      position: fixed; inset: 0; z-index: 1; pointer-events: none;
      background:
        radial-gradient(circle at 50% 40%, rgba(3, 5, 10, 0.14) 0%, rgba(3, 5, 10, 0.56) 75%, rgba(3, 5, 10, 0.82) 100%);
    }

    /* All App Content Sits Cleanly Above the Live 3D Canvas */
    .app-layer { position: relative; z-index: 2; }

    /* Animations */
    @keyframes fade-rise {
      from { opacity: 0; transform: translateY(24px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes step-in {
      from { opacity: 0; transform: translateY(8px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse-dot {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.42; transform: scale(0.84); }
    }
    .fade-rise { opacity: 0; animation: fade-rise 0.8s ease-out forwards; }
    .delay-0 { animation-delay: 0s; }
    .delay-200 { animation-delay: 0.2s; }
    .delay-400 { animation-delay: 0.4s; }

    /* Persistent Glass Navigation Bar */
    .nav-shell {
      position: fixed; top: 0; left: 0; right: 0; z-index: 50;
      transition: background-color 0.3s ease, border-color 0.3s ease, backdrop-filter 0.3s ease;
    }
    .nav-shell.scrolled {
      background: rgba(5, 8, 16, 0.72);
      backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px);
      border-bottom: 1px solid var(--border);
    }
    .nav-inner {
      max-width: 1280px; margin: 0 auto; padding: 20px 32px;
      display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 16px;
    }
    .brand {
      font-family: 'Instrument Serif', serif; font-size: 30px; font-weight: 400;
      line-height: 1; color: var(--text); text-decoration: none; letter-spacing: -0.5px;
      justify-self: start; text-shadow: 0 2px 18px rgba(0, 0, 0, 0.85);
    }
    .brand sup { font-family: 'Inter', sans-serif; font-size: 11px; font-weight: 500; margin-left: 2px; color: var(--neon-1); }
    .nav-links { display: flex; align-items: center; gap: 36px; list-style: none; margin: 0; padding: 0; }
    .nav-links a {
      font-size: 14px; font-weight: 500; color: rgba(248, 250, 252, 0.85); text-decoration: none;
      padding-bottom: 3px; border-bottom: 1.5px solid transparent;
      transition: border-color 0.2s ease, color 0.2s ease;
      text-shadow: 0 1px 10px rgba(0, 0, 0, 0.7);
    }
    .nav-links a:hover, .nav-links a:focus-visible { border-bottom-color: var(--neon-1); color: #ffffff; }
    .nav-cta-wrap { justify-self: end; display: flex; align-items: center; gap: 10px; }

    /* Pill Buttons (Glass & High-Contrast White) */
    .pill-btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      border: 1px solid transparent; border-radius: 9999px;
      background: #ffffff; color: #050810;
      font-family: 'Inter', sans-serif; font-weight: 600; text-decoration: none; cursor: pointer;
      white-space: nowrap;
      transition: transform 0.2s ease, box-shadow 0.25s ease, background-color 0.2s ease, border-color 0.2s ease;
      box-shadow: 0 6px 22px rgba(0, 0, 0, 0.35);
    }
    .pill-btn:hover:not(:disabled) {
      transform: scale(1.03);
      box-shadow: 0 0 22px var(--neon-1-soft), 0 8px 26px rgba(0, 0, 0, 0.45);
    }
    .pill-btn:active:not(:disabled) { transform: scale(0.985); }
    .pill-btn:disabled { opacity: 0.42; cursor: not-allowed; }
    .pill-btn-sm { padding: 10px 22px; font-size: 13.5px; }
    .pill-btn-xs { padding: 7px 14px; font-size: 12px; font-weight: 500; box-shadow: none; }
    .pill-btn-hero { padding: 18px 46px; font-size: 15.5px; }
    .pill-btn-glass {
      background: rgba(255, 255, 255, 0.08); color: #ffffff;
      border: 1px solid rgba(255, 255, 255, 0.22);
      backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
      box-shadow: none;
    }
    .pill-btn-glass:hover:not(:disabled) {
      background: rgba(255, 255, 255, 0.16);
      border-color: var(--neon-1);
    }
    .pill-btn-danger {
      background: var(--err-bg); color: var(--err); border: 1px solid var(--err-border); box-shadow: none;
    }
    .swatches { display: inline-flex; align-items: center; gap: 4px; }
    .swatch-dot {
      width: 9px; height: 9px; border-radius: 9999px;
      border: 1px solid rgba(255, 255, 255, 0.7); display: inline-block;
    }

    /* Glass Status Pills */
    .status-pill {
      display: inline-flex; align-items: center; gap: 7px; padding: 6px 14px; border-radius: 9999px;
      font-size: 12px; font-weight: 500; line-height: 1.2;
      background: rgba(255, 255, 255, 0.08); border: 1px solid var(--border); color: var(--text);
      backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
    }
    .status-pill.ok { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); }
    .status-pill.warn { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); }
    .status-pill.info { background: var(--info-bg); border-color: var(--info-border); color: var(--info); }
    .status-pill.err { background: var(--err-bg); border-color: var(--err-border); color: var(--err); }
    .dot { width: 7px; height: 7px; border-radius: 9999px; background: currentColor; flex-shrink: 0; }
    .dot.pulse { animation: pulse-dot 1.6s infinite; }

    /* Hero Section */
    .hero {
      position: relative; min-height: 100vh; width: 100%;
      display: flex; align-items: center; justify-content: center;
      padding: 120px 32px 110px; text-align: center;
    }
    .hero-content {
      max-width: 1120px; width: 100%;
      display: flex; flex-direction: column; align-items: center;
    }
    .hero-status { display: inline-flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-bottom: 30px; }
    .hero h1 {
      font-family: 'Instrument Serif', serif; font-weight: 400; font-size: 86px;
      line-height: 0.94; letter-spacing: -2.46px; color: #ffffff;
      margin: 0 0 24px; max-width: 980px; user-select: none;
      text-shadow: 0 0 28px rgba(0, 0, 0, 0.95), 0 4px 20px rgba(0, 0, 0, 0.7);
    }
    .hero h1 em {
      font-style: normal;
      background: linear-gradient(90deg, #ffffff 0%, var(--neon-1) 50%, var(--neon-3) 100%);
      -webkit-background-clip: text; background-clip: text; color: transparent;
      text-shadow: none;
    }
    .hero p {
      font-size: 18px; line-height: 1.625; color: rgba(241, 245, 249, 0.85);
      max-width: 650px; margin: 0 auto; text-wrap: balance;
      text-shadow: 0 2px 16px rgba(0, 0, 0, 0.9);
    }
    .hero-actions { display: flex; flex-wrap: wrap; justify-content: center; gap: 14px; margin-top: 42px; }
    .hero-hint {
      position: absolute; bottom: 32px; left: 50%; transform: translateX(-50%);
      pointer-events: none; display: flex; flex-direction: column; align-items: center; gap: 6px;
      color: rgba(255, 255, 255, 0.56); font-size: 11px; font-weight: 500;
      text-transform: uppercase; letter-spacing: 0.16em;
      animation: pulse-dot 2.8s ease-in-out infinite;
    }

    /* Sections */
    .section {
      max-width: 1280px; margin: 0 auto; padding: 80px 32px;
      scroll-margin-top: 84px;
    }
    #memory { scroll-margin-top: 96px; }
    .section-header {
      display: flex; justify-content: space-between; align-items: flex-end;
      flex-wrap: wrap; gap: 16px; margin-bottom: 28px;
    }
    .eyebrow {
      font-size: 11px; font-weight: 600; text-transform: uppercase;
      letter-spacing: 0.16em; color: var(--neon-1); margin-bottom: 8px;
      text-shadow: 0 0 18px var(--neon-1-soft);
    }
    .section-title {
      font-family: 'Instrument Serif', serif; font-size: 50px; font-weight: 400;
      line-height: 0.96; letter-spacing: -1.4px; color: #ffffff; margin: 0;
      text-shadow: 0 2px 18px rgba(0, 0, 0, 0.75);
    }
    .section-sub {
      font-size: 14px; line-height: 1.6; color: var(--text-muted); max-width: 440px; margin: 0;
    }

    /* Balanced 6-Column Glass Team Rail */
    .team-rail {
      display: grid; grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 10px; margin-bottom: 16px;
    }
    .rail-item {
      border: 1px solid var(--border); border-radius: 14px;
      background: var(--glass); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
      padding: 14px 16px; text-align: left; cursor: pointer;
      display: flex; flex-direction: column; gap: 5px;
      transition: transform 0.2s ease, border-color 0.2s ease, background-color 0.2s ease, box-shadow 0.25s ease;
    }
    .rail-item:hover {
      transform: translateY(-2px); background: rgba(255, 255, 255, 0.09); border-color: var(--border-strong);
    }
    .rail-item.active {
      background: #ffffff; border-color: #ffffff;
      box-shadow: 0 0 26px var(--neon-1-soft), 0 10px 30px rgba(0, 0, 0, 0.45);
    }
    .rail-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
    .rail-num { font-family: 'Instrument Serif', serif; font-size: 18px; line-height: 1; color: var(--text-subtle); }
    .rail-item.active .rail-num { color: rgba(5, 8, 16, 0.55); }
    .rail-tag { font-size: 9px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em; color: var(--neon-1); }
    .rail-item.active .rail-tag { color: #050810; opacity: 0.65; }
    .rail-name { font-size: 13px; font-weight: 600; color: #ffffff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .rail-item.active .rail-name { color: #050810; }

    /* Glass Architectural Stepper */
    .stepper {
      display: flex; align-items: center; justify-content: space-between;
      padding: 13px 20px; border: 1px solid var(--border); border-radius: 14px;
      background: var(--glass); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
      margin-bottom: 18px; overflow-x: auto;
    }
    .step-stage {
      display: inline-flex; align-items: center; gap: 8px; flex-shrink: 0;
      font-size: 12px; font-weight: 500; color: var(--text-subtle); padding: 3px 2px;
      transition: color 0.25s ease;
    }
    .step-stage .s-dot {
      width: 21px; height: 21px; border-radius: 9999px;
      border: 1px solid var(--border-strong); background: rgba(255, 255, 255, 0.04);
      display: inline-flex; align-items: center; justify-content: center;
      font-size: 10px; font-weight: 600; color: var(--text-muted);
    }
    .step-stage.done { color: var(--ok); }
    .step-stage.done .s-dot { background: var(--ok-bg); border-color: var(--ok-border); color: var(--ok); box-shadow: 0 0 12px rgba(134, 239, 172, 0.35); }
    .step-stage.paused { color: var(--warn); }
    .step-stage.paused .s-dot { background: var(--warn-bg); border-color: var(--warn-border); color: var(--warn); box-shadow: 0 0 12px rgba(253, 230, 138, 0.4); }
    .step-stage.active { color: #ffffff; font-weight: 600; }
    .step-stage.active .s-dot { background: var(--neon-1); border-color: var(--neon-1); color: #050810; box-shadow: 0 0 16px var(--neon-1); }
    .step-line { flex: 1; min-width: 18px; height: 1px; background: var(--border); margin: 0 12px; }

    /* Unified Dark Glass Workbench Frame */
    .workbench {
      display: grid; grid-template-columns: minmax(360px, 43%) minmax(0, 57%);
      border: 1px solid var(--border); border-radius: var(--radius-lg);
      overflow: hidden;
      background: var(--glass);
      backdrop-filter: blur(22px); -webkit-backdrop-filter: blur(22px);
      box-shadow: 0 28px 80px -24px rgba(0, 0, 0, 0.8), 0 0 0 1px rgba(255, 255, 255, 0.04) inset;
      min-height: 560px;
    }
    .wb-left {
      background: rgba(6, 9, 18, 0.46); border-right: 1px solid var(--border);
      display: flex; flex-direction: column; min-width: 0;
    }
    .wb-right { display: flex; flex-direction: column; min-width: 0; background: rgba(9, 13, 22, 0.32); }

    .composer-pane { padding: 22px 24px 18px; border-bottom: 1px solid var(--border); }
    .composer-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; margin-bottom: 6px; }
    .composer-title { font-family: 'Instrument Serif', serif; font-size: 30px; font-weight: 400; letter-spacing: -0.5px; line-height: 1.05; margin: 0; color: #ffffff; }
    .composer-desc { font-size: 12.5px; line-height: 1.5; color: var(--text-muted); margin: 0 0 12px; }
    .presets { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    .preset-chip {
      font-size: 11.5px; font-weight: 500; padding: 5px 11px; border-radius: 9999px;
      background: var(--glass-soft); border: 1px solid var(--border); color: var(--text-muted);
      cursor: pointer; transition: all 0.18s ease;
    }
    .preset-chip:hover { border-color: var(--neon-1); color: #ffffff; background: var(--glass-hover); }
    .field-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 8px; }
    .field-label {
      display: block; font-size: 10.5px; font-weight: 600; letter-spacing: 0.08em;
      text-transform: uppercase; color: var(--text-subtle); margin-bottom: 5px;
    }
    input, textarea {
      width: 100%; background: rgba(255, 255, 255, 0.06); color: #ffffff;
      border: 1px solid var(--border); border-radius: var(--radius-md); padding: 10px 12px;
      font-family: 'Inter', sans-serif; font-size: 13.5px; line-height: 1.5;
      transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
    }
    input::placeholder, textarea::placeholder { color: rgba(203, 213, 225, 0.4); }
    input:focus, textarea:focus {
      outline: none; border-color: var(--neon-1); background: rgba(255, 255, 255, 0.09);
      box-shadow: 0 0 0 3px var(--neon-1-soft);
    }
    textarea { min-height: 78px; max-height: 160px; resize: none; }
    .composer-actions { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
    .kbd-hint { font-size: 11px; color: var(--text-subtle); }

    /* Live Timeline */
    .timeline-pane { flex: 1; display: flex; flex-direction: column; padding: 16px 24px 18px; min-height: 220px; }
    .pane-subhead { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
    .pane-subhead .lbl { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: var(--text-subtle); }
    .timeline {
      position: relative; display: flex; flex-direction: column; gap: 10px;
      max-height: 310px; overflow-y: auto; padding-left: 18px; padding-right: 4px;
    }
    .timeline::before {
      content: ''; position: absolute; left: 5px; top: 8px; bottom: 8px;
      width: 1px; background: linear-gradient(180deg, var(--neon-1), var(--neon-3), rgba(255,255,255,0.1));
    }
    .timeline.empty { padding-left: 0; }
    .timeline.empty::before { display: none; }
    .timeline-empty {
      font-size: 13px; color: var(--text-subtle); line-height: 1.6;
      padding: 20px 14px; border: 1px dashed var(--border); border-radius: 12px;
      text-align: center; background: rgba(255, 255, 255, 0.025);
    }
    .step-item {
      position: relative; background: rgba(255, 255, 255, 0.05); border: 1px solid var(--border);
      border-radius: 10px; padding: 10px 12px; animation: step-in 0.28s ease-out both;
    }
    .step-item::before {
      content: ''; position: absolute; left: -17px; top: 14px; width: 9px; height: 9px;
      border-radius: 9999px; background: var(--neon-3); border: 2px solid #060912;
      box-shadow: 0 0 10px var(--neon-3);
    }
    .step-item.kind-handoff::before { background: var(--neon-1); box-shadow: 0 0 10px var(--neon-1); }
    .step-item.kind-router::before { background: #a78bfa; box-shadow: 0 0 10px #a78bfa; }
    .step-item.kind-memory::before { background: var(--neon-2); box-shadow: 0 0 10px var(--neon-2); }
    .step-item.kind-hitl::before { background: #fbbf24; box-shadow: 0 0 10px #fbbf24; }
    .step-item.kind-grader::before { background: #38bdf8; box-shadow: 0 0 10px #38bdf8; }
    .step-item.kind-hitl { background: var(--warn-bg); border-color: var(--warn-border); }
    .step-item.kind-memory { background: var(--ok-bg); border-color: var(--ok-border); }
    .step-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .step-title { font-size: 12.5px; font-weight: 600; color: #ffffff; }
    .step-time { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 10.5px; color: var(--text-subtle); }
    .step-role { font-size: 10.5px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-subtle); margin: 2px 0 4px; }
    .step-detail {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px;
      line-height: 1.48; color: var(--text-muted); white-space: pre-wrap; word-break: break-word; margin: 0;
    }
    .step-details-toggle { margin-top: 4px; }
    .step-details-toggle summary { font-size: 11px; font-weight: 500; color: var(--neon-1); cursor: pointer; user-select: none; }

    /* Output Pane */
    .output-head {
      padding: 18px 26px; border-bottom: 1px solid var(--border);
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
    }
    .output-head-left { display: flex; align-items: center; gap: 10px; }
    .output-head h4 { font-family: 'Instrument Serif', serif; font-size: 28px; font-weight: 400; margin: 0; color: #ffffff; }
    .output-tools { display: flex; align-items: center; gap: 6px; }
    .output-scroll { flex: 1; padding: 24px 26px; overflow-y: auto; max-height: 540px; display: flex; flex-direction: column; gap: 16px; }

    /* HITL Approval Sheet */
    .hitl-panel {
      display: none; border: 1px solid var(--warn-border); background: var(--warn-bg);
      border-radius: 14px; padding: 16px 18px; animation: step-in 0.3s ease-out both;
    }
    .hitl-panel.visible { display: block; }
    .hitl-title { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; color: var(--warn); margin-bottom: 8px; }
    .hitl-prompt {
      font-size: 13px; line-height: 1.55; color: #fefce8; white-space: pre-wrap;
      background: rgba(0, 0, 0, 0.32); border: 1px solid var(--warn-border);
      border-radius: 10px; padding: 10px 12px; margin-bottom: 10px; max-height: 170px; overflow: auto;
    }
    .hitl-btns { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }

    /* Markdown Output Canvas */
    .output-body { flex: 1; font-size: 14.5px; line-height: 1.72; color: var(--text); word-break: break-word; }
    .output-body p { margin: 0 0 12px; color: rgba(248, 250, 252, 0.9); }
    .output-body h1, .output-body h2, .output-body h3 { font-family: 'Instrument Serif', serif; font-weight: 400; line-height: 1.12; margin: 18px 0 8px; color: #ffffff; }
    .output-body h1 { font-size: 32px; }
    .output-body h2 { font-size: 26px; }
    .output-body h3 { font-size: 21px; }
    .output-body ul, .output-body ol { margin: 6px 0 14px; padding-left: 22px; }
    .output-body li { margin: 4px 0; color: rgba(248, 250, 252, 0.88); }
    .output-body code {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px;
      background: rgba(255, 255, 255, 0.1); border: 1px solid var(--border); border-radius: 5px; padding: 1px 6px; color: #f8fafc;
    }
    .output-body pre {
      background: rgba(0, 0, 0, 0.55); border: 1px solid var(--border); border-radius: 12px;
      padding: 14px; overflow-x: auto; font-size: 12.5px; line-height: 1.5; margin: 10px 0 14px;
    }
    .output-body pre code { background: none; border: none; padding: 0; }
    .output-body a { color: var(--info); text-decoration: underline; text-underline-offset: 3px; }
    .output-empty {
      height: 100%; min-height: 280px; display: flex; flex-direction: column;
      justify-content: center; align-items: center; text-align: center; gap: 16px; color: var(--text-subtle);
    }
    .output-empty h5 { font-family: 'Instrument Serif', serif; font-size: 32px; font-weight: 400; margin: 0; color: #ffffff; }
    .guide-steps { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; font-size: 12px; }
    .guide-steps span {
      padding: 6px 12px; border-radius: 9999px; background: var(--glass-soft); border: 1px solid var(--border); color: var(--text-muted);
    }
    .raw-pre {
      margin: 0; background: rgba(0, 0, 0, 0.48); border: 1px solid var(--border); border-radius: 12px;
      padding: 14px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 12px; line-height: 1.55; white-space: pre-wrap; color: var(--text-muted);
    }

    /* Recent Sessions Bar */
    .wb-footer {
      border-top: 1px solid var(--border); background: rgba(6, 9, 18, 0.5);
      padding: 12px 26px; display: flex; align-items: center; justify-content: space-between;
      flex-wrap: wrap; gap: 10px;
    }
    .threads-bar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .thread-chip {
      border: 1px solid var(--border); background: var(--glass-soft); color: var(--text-muted);
      border-radius: 9999px; padding: 5px 11px; font-size: 11.5px; font-weight: 500;
      cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
      transition: all 0.18s ease;
    }
    .thread-chip:hover { border-color: var(--neon-1); color: #ffffff; }
    .thread-chip .t-dot { width: 6px; height: 6px; border-radius: 9999px; background: var(--ok); }
    .thread-chip .t-dot.interrupted { background: var(--warn); }
    .thread-chip .t-dot.error { background: var(--err); }
    .session-meta { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; color: var(--text-subtle); }

    /* Glass Numbered Architectural Index */
    .index-grid {
      display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    .index-row {
      display: grid; grid-template-columns: 44px 1fr auto; align-items: center; gap: 12px;
      padding: 18px 22px; border: 1px solid var(--border); border-radius: 16px;
      background: var(--glass); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
      transition: transform 0.2s ease, border-color 0.2s ease, background-color 0.2s ease;
    }
    .index-row:hover { transform: translateY(-2px); border-color: var(--neon-1); background: rgba(255, 255, 255, 0.08); }
    .index-num { font-family: 'Instrument Serif', serif; font-size: 26px; color: var(--neon-1); }
    .index-name { font-family: 'Instrument Serif', serif; font-size: 25px; line-height: 1.1; color: #ffffff; }
    .index-path {
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 11px; color: var(--text-subtle); margin-top: 3px; word-break: normal; overflow-wrap: break-word;
    }
    .index-action {
      font-size: 12px; font-weight: 500; color: #ffffff;
      padding: 6px 12px; border-radius: 9999px; border: 1px solid var(--border-strong);
      background: var(--glass-soft); cursor: pointer; transition: all 0.2s ease;
    }
    .index-action:hover { background: #ffffff; color: #050810; border-color: #ffffff; }

    /* Glass KPI Strip & Auxiliary Cards */
    .kpi-grid {
      display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px; margin-bottom: 22px;
    }
    .kpi-card {
      background: var(--glass); border: 1px solid var(--border); border-radius: 16px;
      backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
      padding: 22px 26px; display: flex; flex-direction: column; justify-content: space-between;
    }
    .kpi-label { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.12em; color: var(--text-subtle); margin-bottom: 6px; }
    .kpi-value {
      font-family: 'Instrument Serif', serif; font-size: 42px; line-height: 1.05;
      min-height: 44px; display: flex; align-items: flex-end; letter-spacing: -1px; color: #ffffff;
    }
    .kpi-sub { font-size: 12px; color: var(--text-muted); margin-top: 6px; }

    .aux-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; }
    .panel {
      background: var(--glass); border: 1px solid var(--border); border-radius: var(--radius-lg);
      backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
      padding: 26px; display: flex; flex-direction: column; gap: 12px;
    }
    .panel h3 { font-family: 'Instrument Serif', serif; font-size: 32px; font-weight: 400; margin: 0; color: #ffffff; }
    .panel p { margin: 0; font-size: 13.5px; line-height: 1.55; color: var(--text-muted); }
    .search-row { display: flex; gap: 8px; }
    .result-list { display: flex; flex-direction: column; gap: 8px; max-height: 260px; overflow-y: auto; }
    .result-card {
      background: rgba(255, 255, 255, 0.05); border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px;
    }
    .result-card a { font-size: 13.5px; font-weight: 600; color: #ffffff; text-decoration: none; }
    .result-card a:hover { color: var(--neon-1); text-decoration: underline; }
    .result-card .rc-meta { font-size: 10px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--neon-1); margin: 3px 0 5px; }
    .result-card p { font-size: 12.5px; line-height: 1.5; color: var(--text-muted); margin: 0; }

    .eval-row {
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
      background: rgba(255, 255, 255, 0.05); border: 1px solid var(--border); border-radius: 10px; padding: 10px 14px;
    }
    .eval-row strong { font-size: 13px; color: #ffffff; }
    .eval-row .ev-sub { font-size: 11.5px; color: var(--text-subtle); }

    .memory-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-top: 8px; }
    .mem-col {
      background: rgba(255, 255, 255, 0.04); border: 1px solid var(--border); border-radius: 14px; padding: 16px;
    }
    .mem-col h4 { font-family: 'Instrument Serif', serif; font-size: 23px; font-weight: 400; margin: 0 0 10px; color: #ffffff; }
    .mem-entry { font-size: 12.5px; line-height: 1.5; color: var(--text-muted); padding: 8px 0; border-top: 1px solid var(--border); }
    .mem-entry:first-of-type { border-top: none; padding-top: 2px; }

    footer {
      border-top: 1px solid var(--border); padding: 40px 32px; text-align: center;
      color: var(--text-subtle); font-size: 13px;
      background: rgba(3, 5, 10, 0.55); backdrop-filter: blur(14px);
    }
    footer strong { font-family: 'Instrument Serif', serif; font-size: 22px; font-weight: 400; color: #ffffff; margin-right: 8px; }

    /* Responsive */
    @media (max-width: 1100px) {
      .team-rail { grid-template-columns: repeat(3, minmax(0, 1fr)); }
      .workbench { grid-template-columns: 1fr; }
      .wb-left { border-right: none; border-bottom: 1px solid var(--border); }
      .memory-grid { grid-template-columns: 1fr; }
    }
    @media (max-width: 900px) {
      .index-grid, .aux-grid, .kpi-grid { grid-template-columns: 1fr; }
      .nav-links { display: none; }
      .nav-inner { grid-template-columns: 1fr auto; }
    }
    @media (max-width: 640px) {
      .team-rail { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .field-grid { grid-template-columns: 1fr; }
      .nav-inner { padding: 16px 20px; }
      .hero { padding: 108px 20px 80px; }
      .hero h1 { font-size: 48px; letter-spacing: -1.4px; }
      .hero p { font-size: 15.5px; }
      .section { padding: 56px 20px; }
      .section-title { font-size: 36px; }
      .composer-pane, .timeline-pane, .output-head, .output-scroll { padding: 18px; }
    }
  </style>
</head>
<body>
  <!-- Fixed Full-App 3D Neon Tubes Canvas + Aurora Fallback -->
  <div class="tubes-backdrop" id="tubes-backdrop" aria-hidden="true">
    <canvas id="tubes-canvas" class="tubes-canvas"></canvas>
  </div>
  <div class="tubes-scrim" aria-hidden="true"></div>

  <div class="app-layer">
    <!-- Persistent Dark Glass Navigation Bar -->
    <header class="nav-shell" id="nav-shell">
      <nav class="nav-inner">
        <a href="#" class="brand">LangGraph<sup>®</sup></a>
        <ul class="nav-links">
          <li><a href="#studio">Live Studio</a></li>
          <li><a href="#agents">Architecture</a></li>
          <li><a href="#evaluations">Evaluations</a></li>
          <li><a href="#memory">Memory</a></li>
        </ul>
        <div class="nav-cta-wrap">
          <button type="button" class="pill-btn pill-btn-xs pill-btn-glass" onclick="window.__randomizeTubes && window.__randomizeTubes()" title="Randomize 3D neon tube colors">
            <span class="swatches" id="nav-swatches">
              <span class="swatch-dot" style="background:#f967fb"></span>
              <span class="swatch-dot" style="background:#53bc28"></span>
              <span class="swatch-dot" style="background:#6958d5"></span>
            </span>
          </button>
          <a href="#studio" class="pill-btn pill-btn-sm">Launch Studio</a>
        </div>
      </nav>
    </header>

    <!-- Full-Screen 3D Neon Tubes Hero -->
    <section class="hero" id="top">
      <div class="hero-content">
        <div class="hero-status fade-rise delay-0" id="status-badges">
          <span class="status-pill"><span class="dot pulse"></span> Initializing runtime…</span>
        </div>
        <h1 class="fade-rise delay-0">
          Orchestrate <em>autonomous</em> agent teams in 3D space
        </h1>
        <p class="fade-rise delay-200">
          Move your cursor anywhere to steer the neon tubes—click empty space to shift the entire app spectrum.
          Watch specialized AI teams plan, delegate, verify facts, and pause for approval live.
        </p>
        <div class="hero-actions fade-rise delay-400">
          <a href="#studio" class="pill-btn pill-btn-hero">Open the live studio</a>
          <button type="button" class="pill-btn pill-btn-hero pill-btn-glass" style="padding:17px 28px;font-size:14.5px;" onclick="window.__randomizeTubes && window.__randomizeTubes()">
            <span class="swatches" id="hero-swatches">
              <span class="swatch-dot" style="background:#f967fb"></span>
              <span class="swatch-dot" style="background:#53bc28"></span>
              <span class="swatch-dot" style="background:#6958d5"></span>
            </span>
            <span>Shift Spectrum</span>
          </button>
        </div>
      </div>
      <div class="hero-hint">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="m4 4 7.07 17 2.51-7.39L21 11.07z"/>
          <path d="M13 13l6 6"/>
        </svg>
        <span>Click anywhere to randomize</span>
      </div>
    </section>

    <!-- Live Multi-Agent Studio Workbench -->
    <section class="section" id="studio">
      <div class="section-header">
        <div>
          <div class="eyebrow">Multi-Agent Command Center</div>
          <h2 class="section-title">Live streaming orchestration</h2>
        </div>
        <p class="section-sub">
          Select any team to watch handoffs, tool calls, memory updates, and human approvals stream side by side over the live 3D canvas.
        </p>
      </div>

      <div class="team-rail" id="team-rail"></div>
      <div class="stepper" id="stepper"></div>

      <div class="workbench">
        <div class="wb-left">
          <div class="composer-pane">
            <div class="composer-head">
              <h3 class="composer-title" id="wf-title">Music Store Support Team</h3>
              <span class="status-pill" id="stream-badge"><span class="dot"></span> Idle</span>
            </div>
            <p class="composer-desc" id="wf-desc">Account verification → Memory recall → Supervisor routes to Catalog &amp; Invoice specialists → Memory update.</p>
            <div class="presets" id="preset-chips"></div>

            <div id="input-standard">
              <label class="field-label" for="wf-prompt">Task or Message</label>
              <textarea id="wf-prompt" placeholder="Describe what the team should do..."></textarea>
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
              <label class="field-label" for="em-body">Email Thread</label>
              <textarea id="em-body">Hi, are you free tomorrow at 2 PM for a 30-minute API review?</textarea>
            </div>

            <div class="composer-actions">
              <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                <button class="pill-btn pill-btn-sm" id="run-btn" onclick="startWorkflow()">Run Flow</button>
                <button class="pill-btn pill-btn-xs pill-btn-glass" onclick="clearStudio()">Reset</button>
              </div>
              <span class="kbd-hint">Ctrl / ⌘ + Enter</span>
            </div>
          </div>

          <div class="timeline-pane">
            <div class="pane-subhead">
              <span class="lbl">Activity Timeline</span>
              <span class="status-pill" id="step-counter" style="padding:3px 10px;font-size:11px;">0 steps</span>
            </div>
            <div class="timeline empty" id="timeline">
              <div class="timeline-empty">
                Every node transition, sub-agent handoff, tool call, and memory write streams here in real time.
              </div>
            </div>
          </div>
        </div>

        <div class="wb-right">
          <div class="output-head">
            <div class="output-head-left">
              <h4>Response</h4>
              <span class="status-pill" id="timer-pill" style="display:none;padding:3px 10px;font-size:11px;"></span>
            </div>
            <div class="output-tools">
              <button class="pill-btn pill-btn-xs pill-btn-glass" id="toggle-raw-btn" onclick="toggleRaw()">Raw</button>
              <button class="pill-btn pill-btn-xs pill-btn-glass" id="copy-btn" onclick="copyOutput()">Copy</button>
            </div>
          </div>

          <div class="output-scroll">
            <div class="hitl-panel" id="hitl-panel">
              <div class="hitl-title">Paused — Human Approval Required</div>
              <div class="hitl-prompt" id="hitl-prompt"></div>
              <label class="field-label" for="hitl-input">Your reply or edited payload</label>
              <textarea id="hitl-input" placeholder="Provide your response, edited content, or rejection note..."></textarea>
              <div class="hitl-btns" id="hitl-btns"></div>
            </div>

            <div class="output-body" id="output-body">
              <div class="output-empty">
                <h5>Ready when you are</h5>
                <div class="guide-steps">
                  <span>1. Select a team</span>
                  <span>2. Choose a scenario</span>
                  <span>3. Watch live handoffs</span>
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

    <!-- Numbered Architectural Registry -->
    <section class="section" id="agents">
      <div class="section-header">
        <div>
          <div class="eyebrow">Architecture Registry</div>
          <h2 class="section-title">Ten orchestrated graphs</h2>
        </div>
        <p class="section-sub">
          Every workflow registered in <code>langgraph.json</code> and ready for both this live web studio and <code>langgraph dev</code>.
        </p>
      </div>
      <div class="index-grid" id="graph-list"></div>
    </section>

    <!-- Search, Evaluations & Cross-Agent Memory -->
    <section class="section" id="evaluations">
      <div class="section-header">
        <div>
          <div class="eyebrow">Quality Assurance &amp; Retrieval</div>
          <h2 class="section-title">Search, evaluations &amp; memory</h2>
        </div>
        <p class="section-sub">
          Live accuracy metrics from <code>eval_results.json</code>, zero-key web retrieval, and persistent memory across threads.
        </p>
      </div>

      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-label">Evaluation Accuracy</div>
          <div class="kpi-value" id="kpi-score">—</div>
          <div class="kpi-sub" id="kpi-mode">Loading latest results…</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Checks Passed</div>
          <div class="kpi-value" id="kpi-passed">—</div>
          <div class="kpi-sub">Email triage &amp; grounded RAG</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Active Engine</div>
          <div class="kpi-value" id="kpi-model" style="font-size:32px;">—</div>
          <div class="kpi-sub" id="kpi-search">Zero-key search ready</div>
        </div>
      </div>

      <div class="aux-grid">
        <article class="panel">
          <div class="eyebrow">Zero-Key Retrieval</div>
          <h3>Free Web Search</h3>
          <p>DuckDuckGo HTML, Instant Answer API, docs fallback, and Wikipedia—no API key required.</p>
          <div class="search-row">
            <input id="search-q" value="LangGraph multi-agent workflows" placeholder="Search the web..." />
            <button class="pill-btn pill-btn-sm" onclick="runQuickSearch()">Search</button>
          </div>
          <div class="result-list" id="search-results">
            <div class="result-card">
              <p style="margin-bottom:8px;">Try a quick search across free web &amp; documentation sources:</p>
              <div class="presets" style="margin-bottom:0;">
                <button class="preset-chip" onclick="document.getElementById('search-q').value='LangGraph multi-agent workflows';runQuickSearch()">LangGraph workflows</button>
                <button class="preset-chip" onclick="document.getElementById('search-q').value='Deep Agents harness';runQuickSearch()">Deep Agents</button>
                <button class="preset-chip" onclick="document.getElementById('search-q').value='Self-Corrective RAG';runQuickSearch()">Corrective RAG</button>
              </div>
            </div>
          </div>
        </article>

        <article class="panel">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;">
            <div>
              <div class="eyebrow">Automated Pipeline</div>
              <h3>Experiment Evaluations</h3>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button class="pill-btn pill-btn-xs pill-btn-glass" onclick="runEval(true)">Dry-Run</button>
              <button class="pill-btn pill-btn-xs" onclick="runEval(false)">Run Live</button>
            </div>
          </div>
          <p>Verify graph wiring offline or score live responses with your active free model.</p>
          <div class="result-list" id="eval-results"></div>
        </article>
      </div>

      <article class="panel" id="memory" style="margin-top:20px;">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
          <div>
            <div class="eyebrow">Persistent Cross-Thread Store</div>
            <h3>Saved Multi-Agent Memory</h3>
            <p>Human-readable memories recalled by Email Triage, Music Store, and Deep Agent runs.</p>
          </div>
          <div style="display:flex;gap:8px;">
            <button class="pill-btn pill-btn-xs pill-btn-glass" onclick="loadMemory()">Refresh</button>
            <button class="pill-btn pill-btn-xs pill-btn-glass" onclick="toggleMemRaw()">JSON</button>
          </div>
        </div>
        <div class="memory-grid" id="mem-cards"></div>
        <pre class="raw-pre" id="mem-raw" style="display:none;max-height:220px;overflow:auto;"></pre>
      </article>
    </section>

    <footer>
      <strong>LangGraph®</strong> Multi-Agent 3D Studio · Free AI Models · Zero-Key Search · Tubes Cursor inspired by Kevin Levron
    </footer>
  </div>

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
        { label: 'Verified #1 (Full Team)', text: 'Hi, my customer ID is 1. Show my most recent invoice and recommend rock albums by AC/DC. I love classic rock.' },
        { label: 'Trigger HITL Gate', text: 'I want to check my past invoices and get jazz recommendations.' },
        { label: 'Queen Catalog', text: 'Customer email is luisg@embraer.com.br. What albums do you have by Queen?' },
      ],
      research: [
        { label: 'LangGraph Report', text: 'Research what LangGraph is used for, its core components, and multi-agent patterns. Write a concise structured report with sources.' },
        { label: 'Trigger Clarifier HITL', text: 'Compare AI agent frameworks.' },
      ],
      deep_agent: [
        { label: 'LinkedIn Skill + HITL', text: 'Use the linkedin-post skill to write a sharp LinkedIn post about why context engineering beats giant prompts in AI agents. Save it to /final_report.md.' },
        { label: 'Twitter/X Thread', text: 'Use the twitter-post skill to draft a 4-tweet thread explaining multi-agent supervisor architectures.' },
      ],
      email: [
        { label: 'Meeting (Respond)', author: 'alice@company.com', subject: 'Can we meet tomorrow at 2 PM?', body: 'Hi, are you free tomorrow at 2 PM for a 30-minute API review?' },
        { label: 'HR Notice (HITL)', author: 'hr@company.com', subject: 'Reminder: Benefits enrollment closes Friday', body: 'FYI, please review your benefits portal before Friday 5 PM.' },
        { label: 'Promo (Ignore)', author: 'deals@promo.example', subject: '50% OFF limited flash sale!', body: 'Click now for huge discounts.' },
      ],
      rag: [
        { label: 'LangGraph Overview', text: 'What is LangGraph used for?' },
        { label: 'Deep Agents', text: 'What features does Deep Agents provide?' },
      ],
      assistant: [
        { label: 'Tokyo + Sci-Fi', text: 'What is the weather in Tokyo (35.6762, 139.6503) and recommend a sci-fi movie for Alice?' },
        { label: 'London + Comedy', text: 'Check London weather (51.5074, -0.1278) and suggest a comedy for Bob.' },
      ],
    };

    const esc = (s) => String(s ?? '')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

    const syncNavScroll = () => {
      document.getElementById('nav-shell').classList.toggle('scrolled', window.scrollY > 40);
    };
    window.addEventListener('scroll', syncNavScroll, { passive: true });
    syncNavScroll();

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
        `<span class="status-pill ${cls}"><span class="dot pulse"></span> ${esc(prov.provider)} · ${esc(prov.model)}</span>` +
        `<span class="status-pill ok">${esc(prov.search_backend)}</span>` +
        `<span class="status-pill">10 Graphs · Live SSE + HITL</span>`;

      document.getElementById('kpi-model').textContent = prov.model || prov.provider || '—';
      document.getElementById('kpi-search').textContent = prov.search_backend || 'Zero-key search';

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
            ? `<button class="index-action" onclick="jumpToWorkflow('${wf}')">Launch →</button>`
            : `<span style="font-size:11px;color:var(--text-subtle);">Studio</span>`;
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
      b.className = `status-pill ${cls}`.trim();
      b.innerHTML = `<span class="dot ${pulse ? 'pulse' : ''}"></span> ${esc(label)}`;
    }

    function setOutput(text) {
      rawOutputText = text || '';
      const body = document.getElementById('output-body');
      const raw = document.getElementById('output-raw');
      if (!rawOutputText) {
        body.innerHTML = `<div class="output-empty"><h5>Ready when you are</h5><div class="guide-steps"><span>1. Select a team</span><span>2. Choose a scenario</span><span>3. Watch live handoffs</span></div></div>`;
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
      tl.innerHTML = '<div class="timeline-empty">Every node transition, sub-agent handoff, tool call, and memory write streams here in real time.</div>';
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
      document.getElementById('hitl-prompt').textContent = intr.prompt || 'Approval required to continue.';
      const input = document.getElementById('hitl-input');
      input.value = (intr.action_requests && intr.action_requests[0] && intr.action_requests[0].args)
        ? JSON.stringify(intr.action_requests[0].args, null, 2)
        : '';
      const btns = document.getElementById('hitl-btns');
      btns.innerHTML = intr.hitl_mode === 'decision'
        ? `<button class="pill-btn pill-btn-xs" onclick="resumeHitl('approve')">Approve</button>
           <button class="pill-btn pill-btn-xs pill-btn-glass" onclick="resumeHitl('edit')">Edit &amp; Execute</button>
           <button class="pill-btn pill-btn-xs pill-btn-danger" onclick="resumeHitl('reject')">Reject</button>`
        : `<button class="pill-btn pill-btn-xs" onclick="resumeHitl('reply')">Send Reply &amp; Continue</button>
           <button class="pill-btn pill-btn-xs pill-btn-glass" onclick="resumeHitl('skip')">Skip / Close</button>`;
      document.getElementById('hitl-panel').classList.add('visible');
      isRunning = false;
      document.getElementById('run-btn').disabled = false;
      setBadge('Awaiting Approval', 'warn', true);
    }

    function hideHitl() {
      pendingInterrupt = null;
      document.getElementById('hitl-panel').classList.remove('visible');
    }

    async function consumeSSE(url, payload) {
      isRunning = true;
      document.getElementById('run-btn').disabled = true;
      setBadge('Streaming…', 'info', true);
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
          setOutput('Agents are collaborating…');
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
        if (data.status === 'interrupted') setBadge('Awaiting Approval', 'warn', true);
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
        const detail = row.actual ? `${row.expected} → ${row.actual}` : (row.grounded ? 'Grounded verified' : 'Graph compiled');
        return `
          <div class="eval-row">
            <div>
              <strong>${esc(row.id)} · ${esc(row.suite)}</strong>
              <div class="ev-sub">${esc(detail)}${row.latency_s != null ? ' · ' + row.latency_s + 's' : ''}</div>
            </div>
            <span class="status-pill ${badgeCls}" style="padding:4px 10px;font-size:11px;">${badgeTxt}</span>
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
        `<div class="result-card"><p>${dry ? 'Checking graph wiring…' : 'Running live Gemini evaluations…'}</p></div>`;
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
        : '<div class="mem-entry">No email memories yet.</div>';

      const musicHtml = (r.music_profiles || []).length
        ? r.music_profiles.map(p => {
            const mem = (p.value && p.value.memory) || p.value || {};
            const prefs = Array.isArray(mem.music_preferences) ? mem.music_preferences.join(', ') : JSON.stringify(mem);
            return `<div class="mem-entry"><strong>Customer #${esc(mem.customer_id || p.namespace?.[1] || '?')}</strong><br/>${esc(prefs)}</div>`;
          }).join('')
        : '<div class="mem-entry">Run Music Store Team to build a customer profile.</div>';

      const deepHtml = (r.deep_agent_memories || []).length
        ? r.deep_agent_memories.map(d => `<div class="mem-entry"><strong>${esc(d.key)}</strong><br/>${esc(JSON.stringify(d.value).slice(0, 140))}</div>`).join('')
        : '<div class="mem-entry">Approve a Deep Agent write to <code>/memories/</code> to store takeaways.</div>';

      document.getElementById('mem-cards').innerHTML = `
        <div class="mem-col"><h4>Email Notes</h4>${emailHtml}</div>
        <div class="mem-col"><h4>Music Profiles</h4>${musicHtml}</div>
        <div class="mem-col"><h4>Deep Agent Store</h4>${deepHtml}</div>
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

  <!-- Full-App Interactive 3D Neon Tubes Engine (threejs-components) -->
  <script type="module">
    const randomColors = (count) =>
      Array.from({ length: count }, () =>
        "#" + Math.floor(Math.random() * 16777215).toString(16).padStart(6, "0")
      );

    const hexToRgba = (hex, a) => {
      const n = parseInt(hex.slice(1), 16);
      return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
    };

    const syncThemePalette = (tubeColors) => {
      const root = document.documentElement;
      root.style.setProperty("--neon-1", tubeColors[0]);
      root.style.setProperty("--neon-2", tubeColors[1]);
      root.style.setProperty("--neon-3", tubeColors[2]);
      root.style.setProperty("--neon-1-soft", hexToRgba(tubeColors[0], 0.24));
      root.style.setProperty("--neon-2-soft", hexToRgba(tubeColors[1], 0.2));
      root.style.setProperty("--neon-3-soft", hexToRgba(tubeColors[2], 0.24));

      const markup = tubeColors
        .map((c) => `<span class="swatch-dot" style="background:${c}"></span>`)
        .join("");
      const heroSw = document.getElementById("hero-swatches");
      const navSw = document.getElementById("nav-swatches");
      if (heroSw) heroSw.innerHTML = markup;
      if (navSw) navSw.innerHTML = markup;
    };

    let tubesApp = null;
    window.__randomizeTubes = () => {
      const tubeColors = randomColors(3);
      const lightColors = randomColors(4);
      syncThemePalette(tubeColors);
      if (tubesApp?.tubes) {
        tubesApp.tubes.setColors(tubeColors);
        tubesApp.tubes.setLightsColors(lightColors);
      }
    };

    // Click anywhere on open canvas / non-interactive background to shift spectrum app-wide
    document.addEventListener("click", (ev) => {
      if (ev.target.closest("a, button, input, textarea, select, summary, pre, code, .workbench, .panel, .index-row, .kpi-card, .team-rail, .stepper")) {
        return;
      }
      window.__randomizeTubes();
    });

    const initTubes = async () => {
      const canvas = document.getElementById("tubes-canvas");
      if (!canvas) return;
      try {
        const mod = await import(
          "https://cdn.jsdelivr.net/npm/threejs-components@0.0.19/build/cursors/tubes1.min.js"
        );
        const TubesCursor = mod.default;
        tubesApp = TubesCursor(canvas, {
          tubes: {
            colors: ["#f967fb", "#53bc28", "#6958d5"],
            lights: {
              intensity: 200,
              colors: ["#83f36e", "#fe8a2e", "#ff008a", "#60aed5"],
            },
          },
        });
      } catch (err) {
        console.warn("TubesCursor CDN unavailable, using animated neon aurora fallback:", err);
      }
    };

    initTubes();
  </script>
</body>
</html>
"""


_FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="14" fill="#03050a"/>'
    '<circle cx="32" cy="32" r="22" fill="none" stroke="#f967fb" stroke-width="3"/>'
    '<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
    'fill="#ffffff" font-family="Georgia,serif" font-size="28">L</text></svg>'
)


async def favicon(request: Request) -> Response:
    return Response(content=_FAVICON_SVG, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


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
        f"Starting LangGraph® 3D Multi-Agent Hub on http://{host}:{port} | "
        f"LLM: {info['provider']} ({info['model']}) | Search: {info['search_backend']}"
    )
    uvicorn.run(app, host=host, port=port)
