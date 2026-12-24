"""LangGraph 101 Automated Product Hub — Minimalist Editorial UI/UX.

Features an 'Editorial Cinematic' interface (Instrument Serif + Inter,
deep navy-and-white palette, full-bleed serene art video hero, staggered
fade-rise entrance animations, and pill action buttons) wrapping all 10
LangGraph agents registered in `langgraph.json`.

Run:
  .venv\\Scripts\\python.exe app.py
"""

from __future__ import annotations

import importlib
import json
import os
from pathlib import Path

import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, Response
from starlette.routing import Route

from scripts.run_evals import run_evals
from utils.free_search import search_web_raw
from utils.models import get_active_provider_info

ROOT = Path(__file__).resolve().parent
LANGGRAPH_JSON = ROOT / "langgraph.json"
EMAIL_MEMORY_FILE = ROOT / "agents" / "email_agent" / "email_memory.json"

INDEX_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>LangGraph® — Automated Editorial Agent Suite</title>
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
      --bg-fallback: hsl(201, 100%, 13%);
      --ok-bg: #f0fdf4;
      --ok-ink: #166534;
      --ok-border: #bbf7d0;
      --warn-bg: #fffbeb;
      --warn-ink: #92400e;
      --warn-border: #fde68a;
    }

    * {
      box-sizing: border-box;
    }

    html {
      scroll-behavior: smooth;
    }

    body {
      margin: 0;
      font-family: 'Inter', sans-serif;
      font-weight: 400;
      color: var(--navy);
      background: var(--white);
      -webkit-font-smoothing: antialiased;
    }

    /* Animations */
    @keyframes fade-rise {
      from {
        opacity: 0;
        transform: translateY(24px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    .fade-rise {
      opacity: 0;
      animation: fade-rise 0.8s ease-out forwards;
    }

    .delay-0 { animation-delay: 0s; }
    .delay-200 { animation-delay: 0.2s; }
    .delay-400 { animation-delay: 0.4s; }

    /* Navigation Bar (3-column distributed grid) */
    .nav-shell {
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      z-index: 40;
      transition: background-color 0.3s ease, border-color 0.3s ease, backdrop-filter 0.3s ease;
    }

    .nav-shell.scrolled {
      background: rgba(255, 255, 255, 0.86);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid rgba(15, 23, 42, 0.08);
    }

    .nav-inner {
      max-width: 1280px;
      margin: 0 auto;
      padding: 24px 32px;
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      align-items: center;
      gap: 16px;
    }

    .brand {
      font-family: 'Instrument Serif', serif;
      font-size: 30px;
      font-weight: 400;
      line-height: 1;
      color: var(--navy);
      text-decoration: none;
      letter-spacing: -0.5px;
      justify-self: start;
    }

    .brand sup {
      font-family: 'Inter', sans-serif;
      font-size: 11px;
      font-weight: 500;
      vertical-align: super;
      margin-left: 1px;
    }

    .nav-links {
      display: flex;
      align-items: center;
      gap: 40px;
      list-style: none;
      margin: 0;
      padding: 0;
    }

    .nav-links a {
      font-family: 'Inter', sans-serif;
      font-size: 14px;
      font-weight: 500;
      color: var(--navy);
      text-decoration: none;
      transition: opacity 0.2s ease;
    }

    .nav-links a:hover {
      opacity: 0.65;
    }

    .nav-cta-wrap {
      justify-self: end;
    }

    /* Pill Action Buttons */
    .pill-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border: none;
      border-radius: 9999px;
      background-color: var(--black);
      color: var(--white);
      font-family: 'Inter', sans-serif;
      font-weight: 500;
      text-decoration: none;
      cursor: pointer;
      transition: transform 0.2s ease-in-out, opacity 0.2s ease;
    }

    .pill-btn:hover {
      transform: scale(1.03);
    }

    .pill-btn:active {
      transform: scale(0.99);
    }

    .pill-btn-sm {
      padding: 10px 24px;
      font-size: 14px;
    }

    .pill-btn-hero {
      padding: 20px 56px;
      font-size: 16px;
      margin-top: 48px;
    }

    .pill-btn-outline {
      background: transparent;
      color: var(--navy);
      border: 1px solid rgba(15, 23, 42, 0.22);
    }

    .pill-btn-outline:hover {
      background: rgba(15, 23, 42, 0.04);
    }

    /* Hero Section with Full-Bleed Video */
    .hero {
      position: relative;
      min-height: 100vh;
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      background-color: var(--bg-fallback);
    }

    .hero-video {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      object-fit: cover;
      z-index: 0;
    }

    /* Subtle dark ambient overlay (alpha 0.2) + soft readability veil for #0f172a typography */
    .hero-overlay {
      position: absolute;
      inset: 0;
      background:
        radial-gradient(circle at 50% 48%, rgba(255, 255, 255, 0.72) 0%, rgba(255, 255, 255, 0.42) 48%, rgba(15, 23, 42, 0.2) 100%),
        linear-gradient(180deg, rgba(255, 255, 255, 0.52) 0%, rgba(255, 255, 255, 0.14) 55%, rgba(255, 255, 255, 0.96) 100%);
      z-index: 1;
    }

    .hero-content {
      position: relative;
      z-index: 2;
      max-width: 1280px;
      width: 100%;
      padding: 120px 32px 96px;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    .hero-status {
      display: inline-flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 10px;
      margin-bottom: 32px;
    }

    .status-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 14px;
      border-radius: 9999px;
      font-size: 12px;
      font-weight: 500;
      background: rgba(255, 255, 255, 0.78);
      border: 1px solid rgba(15, 23, 42, 0.12);
      color: var(--navy);
      backdrop-filter: blur(8px);
    }

    .status-pill.ok {
      background: rgba(240, 253, 244, 0.9);
      border-color: var(--ok-border);
      color: var(--ok-ink);
    }

    .status-pill.warn {
      background: rgba(255, 251, 235, 0.92);
      border-color: var(--warn-border);
      color: var(--warn-ink);
    }

    .hero h1 {
      font-family: 'Instrument Serif', serif;
      font-weight: 400;
      font-size: 80px;
      line-height: 0.95;
      letter-spacing: -2.46px;
      color: var(--navy);
      margin: 0 0 28px;
      max-width: 980px;
    }

    .hero h1 em {
      font-style: normal;
      color: var(--black);
      text-decoration: underline;
      text-decoration-thickness: 1.5px;
      text-underline-offset: 8px;
      text-decoration-color: rgba(15, 23, 42, 0.28);
    }

    .hero p {
      font-family: 'Inter', sans-serif;
      font-size: 18px;
      font-weight: 400;
      line-height: 1.625;
      color: var(--muted);
      max-width: 670px;
      margin: 0 auto;
    }

    /* Editorial Sections Below Hero */
    .section {
      max-width: 1280px;
      margin: 0 auto;
      padding: 88px 32px;
      border-top: 1px solid var(--border);
    }

    .section:first-of-type {
      border-top: none;
    }

    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 40px;
    }

    .eyebrow {
      font-size: 12px;
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: 0.14em;
      color: var(--muted);
      margin-bottom: 10px;
    }

    .section-title {
      font-family: 'Instrument Serif', serif;
      font-size: 48px;
      font-weight: 400;
      line-height: 1;
      letter-spacing: -1.4px;
      color: var(--navy);
      margin: 0;
    }

    .section-sub {
      font-size: 16px;
      line-height: 1.6;
      color: var(--muted);
      max-width: 520px;
      margin: 0;
    }

    /* Graphs Registry Grid */
    .graphs-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
      gap: 16px;
      list-style: none;
      margin: 0;
      padding: 0;
    }

    .graph-item {
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 20px 22px;
      background: var(--surface);
      transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    }

    .graph-item:hover {
      transform: translateY(-2px);
      border-color: rgba(15, 23, 42, 0.25);
      box-shadow: 0 12px 30px rgba(15, 23, 42, 0.05);
    }

    .graph-item-name {
      font-family: 'Instrument Serif', serif;
      font-size: 24px;
      line-height: 1.15;
      color: var(--navy);
      margin: 0 0 8px;
    }

    .graph-item-path {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 12px;
      color: var(--muted);
      word-break: break-word;
    }

    /* Interactive Workspace Cards */
    .workspace-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 24px;
    }

    .panel {
      background: var(--surface-soft);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 32px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .panel h3 {
      font-family: 'Instrument Serif', serif;
      font-size: 32px;
      font-weight: 400;
      letter-spacing: -0.6px;
      line-height: 1.05;
      margin: 0;
      color: var(--navy);
    }

    .panel p {
      margin: 0;
      font-size: 14px;
      line-height: 1.6;
      color: var(--muted);
    }

    .field-label {
      font-size: 12px;
      font-weight: 500;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: var(--muted);
      margin-top: 4px;
    }

    input,
    textarea {
      width: 100%;
      background: var(--white);
      color: var(--navy);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px 14px;
      font-family: 'Inter', sans-serif;
      font-size: 14px;
      line-height: 1.5;
      transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    input:focus,
    textarea:focus {
      outline: none;
      border-color: var(--navy);
      box-shadow: 0 0 0 3px rgba(15, 23, 42, 0.08);
    }

    textarea {
      min-height: 86px;
      resize: vertical;
    }

    .btn-row {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      margin-top: 4px;
    }

    pre.output {
      margin: 6px 0 0;
      background: var(--white);
      color: var(--navy);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 12px;
      line-height: 1.55;
      overflow: auto;
      max-height: 240px;
      white-space: pre-wrap;
    }

    /* Footer */
    footer {
      border-top: 1px solid var(--border);
      padding: 40px 32px;
      text-align: center;
      color: var(--muted);
      font-size: 13px;
    }

    footer strong {
      font-family: 'Instrument Serif', serif;
      font-size: 20px;
      font-weight: 400;
      color: var(--navy);
      margin-right: 8px;
    }

    /* Responsive */
    @media (max-width: 900px) {
      .workspace-grid {
        grid-template-columns: 1fr;
      }
      .nav-links {
        display: none;
      }
      .nav-inner {
        grid-template-columns: 1fr auto;
      }
    }

    @media (max-width: 640px) {
      .nav-inner {
        padding: 18px 20px;
      }
      .hero-content {
        padding: 108px 20px 72px;
      }
      .hero h1 {
        font-size: 48px;
        letter-spacing: -1.4px;
      }
      .hero p {
        font-size: 16px;
      }
      .section {
        padding: 64px 20px;
      }
      .section-title {
        font-size: 38px;
      }
      .panel {
        padding: 24px;
      }
    }
  </style>
</head>
<body>
  <!-- Navigation Bar -->
  <header class="nav-shell" id="nav-shell">
    <nav class="nav-inner">
      <a href="#" class="brand">LangGraph<sup>®</sup></a>
      <ul class="nav-links">
        <li><a href="#agents">Agents</a></li>
        <li><a href="#workspace">Workspace</a></li>
        <li><a href="#evaluations">Evaluations</a></li>
        <li><a href="#memory">Memory</a></li>
      </ul>
      <div class="nav-cta-wrap">
        <a href="#workspace" class="pill-btn pill-btn-sm">Launch Suite</a>
      </div>
    </nav>
  </header>

  <!-- Full-Bleed Editorial Cinematic Hero -->
  <section class="hero">
    <video
      class="hero-video"
      src="https://designerstephen.github.io/public-assets/videos/serene-art-hero.mp4"
      autoplay
      muted
      loop
      playsinline
      aria-hidden="true"
    ></video>
    <div class="hero-overlay"></div>

    <div class="hero-content">
      <div class="hero-status fade-rise delay-0" id="status-badges">
        <span class="status-pill">Connecting to runtime…</span>
      </div>
      <h1 class="fade-rise delay-0">
        Orchestrate <em>autonomous</em> intelligence with quiet precision
      </h1>
      <p class="fade-rise delay-200">
        A unified multi-agent studio combining self-corrective RAG, stateful email triage,
        parallel research, and automated evaluations—powered seamlessly by free AI models
        and zero-key web search.
      </p>
      <a href="#workspace" class="pill-btn pill-btn-hero fade-rise delay-400">
        Explore the workspace
      </a>
    </div>
  </section>

  <!-- Registered Graphs Directory -->
  <section class="section" id="agents">
    <div class="section-header">
      <div>
        <div class="eyebrow">Architecture Registry</div>
        <h2 class="section-title">Ten orchestrated graphs</h2>
      </div>
      <p class="section-sub">
        Every diagram from <code>langgraph-101/images</code> compiled and wired through
        free-first model routing in <code>utils/models.py</code>.
      </p>
    </div>
    <ul class="graphs-grid" id="graph-list"></ul>
  </section>

  <!-- Interactive Agent Workspace -->
  <section class="section" id="workspace">
    <div class="section-header">
      <div>
        <div class="eyebrow">Interactive Studio</div>
        <h2 class="section-title">Run agents in real time</h2>
      </div>
      <p class="section-sub">
        Execute live workflows directly against your configured free model and
        DuckDuckGo + Wikipedia search fallback.
      </p>
    </div>

    <div class="workspace-grid">
      <!-- Free Web Search -->
      <article class="panel">
        <div class="eyebrow">Zero-Key Retrieval</div>
        <h3>Free Web Search</h3>
        <p>DuckDuckGo HTML search with Wikipedia API fallback (auto-upgrades to Tavily if configured).</p>
        <label class="field-label" for="search-q">Query</label>
        <input id="search-q" value="LangGraph multi-agent systems" placeholder="Enter search query..." />
        <div class="btn-row">
          <button class="pill-btn pill-btn-sm" onclick="runSearch()">Search Web</button>
        </div>
        <pre class="output" id="search-out">Ready.</pre>
      </article>

      <!-- Self-Corrective RAG -->
      <article class="panel">
        <div class="eyebrow">Grounded Synthesis</div>
        <h3>Self-Corrective RAG</h3>
        <p>Retrieve → Grade relevance → Generate cited answer → Verify against hallucinations.</p>
        <label class="field-label" for="rag-q">Question</label>
        <input id="rag-q" value="What is LangGraph used for?" placeholder="Ask a grounded question..." />
        <div class="btn-row">
          <button class="pill-btn pill-btn-sm" onclick="runRAG()">Run Corrective RAG</button>
        </div>
        <pre class="output" id="rag-out">Ready.</pre>
      </article>

      <!-- Email Triage + Memory -->
      <article class="panel">
        <div class="eyebrow">Stateful Communication</div>
        <h3>Email Triage &amp; Memory</h3>
        <p>Load prior context → Classify (ignore, notify, respond) → Draft reply → Persist memory.</p>
        <label class="field-label" for="em-author">From</label>
        <input id="em-author" value="alice@company.com" placeholder="From" />
        <label class="field-label" for="em-subject">Subject</label>
        <input id="em-subject" value="Can we meet tomorrow at 2 PM?" placeholder="Subject" />
        <label class="field-label" for="em-body">Email Thread</label>
        <textarea id="em-body">Hi, are you free tomorrow at 2 PM for a 30-minute API review?</textarea>
        <div class="btn-row">
          <button class="pill-btn pill-btn-sm" onclick="runEmail()">Triage Email</button>
        </div>
        <pre class="output" id="em-out">Ready.</pre>
      </article>

      <!-- 101 Weather & Assistant -->
      <article class="panel">
        <div class="eyebrow">Tool-Calling Foundation</div>
        <h3>Personal Assistant</h3>
        <p>Live Open-Meteo weather lookup paired with user preferences and tailored recommendations.</p>
        <label class="field-label" for="a101-q">Prompt</label>
        <textarea id="a101-q">What is the weather in Tokyo (35.6762, 139.6503) and recommend a sci-fi movie for Alice?</textarea>
        <div class="btn-row">
          <button class="pill-btn pill-btn-sm" onclick="run101()">Run Assistant</button>
        </div>
        <pre class="output" id="a101-out">Ready.</pre>
      </article>
    </div>
  </section>

  <!-- Evaluations & Memory -->
  <section class="section" id="evaluations">
    <div class="section-header">
      <div>
        <div class="eyebrow">Quality Assurance</div>
        <h2 class="section-title">Evaluations &amp; memory</h2>
      </div>
      <p class="section-sub">
        Automated dataset → application → evaluator pipelines saved to <code>eval_results.json</code>,
        alongside cross-thread memory notes.
      </p>
    </div>

    <div class="workspace-grid">
      <article class="panel">
        <div class="eyebrow">Automated Pipeline</div>
        <h3>Experiment Evaluations</h3>
        <p>Validate graph wiring offline or score live routing accuracy and RAG grounding.</p>
        <div class="btn-row">
          <button class="pill-btn pill-btn-sm" onclick="runEval(true)">Dry-Run Check</button>
          <button class="pill-btn pill-btn-sm pill-btn-outline" onclick="runEval(false)">Run Live Evals</button>
        </div>
        <pre class="output" id="eval-out">Ready.</pre>
      </article>

      <article class="panel" id="memory">
        <div class="eyebrow">Long-Term Store</div>
        <h3>Saved Email Memory</h3>
        <p>Persistent interaction notes written across threads by the email agent's memory node.</p>
        <div class="btn-row">
          <button class="pill-btn pill-btn-sm pill-btn-outline" onclick="loadMemory()">Refresh Memory</button>
        </div>
        <pre class="output" id="mem-out">No memories saved yet.</pre>
      </article>
    </div>
  </section>

  <footer>
    <strong>LangGraph®</strong> Automated Free-AI Agent Suite · Editorial Cinematic Edition
  </footer>

  <script>
    const fmt = (obj) => JSON.stringify(obj, null, 2);

    window.addEventListener('scroll', () => {
      const nav = document.getElementById('nav-shell');
      nav.classList.toggle('scrolled', window.scrollY > 40);
    }, { passive: true });

    async function loadStatus() {
      const r = await fetch('/api/status').then(x => x.json());
      const cls = r.provider.provider === 'unconfigured' ? 'warn' : 'ok';
      document.getElementById('status-badges').innerHTML =
        `<span class="status-pill ${cls}">LLM · ${r.provider.provider} (${r.provider.model})</span>` +
        `<span class="status-pill ok">Search · ${r.provider.search_backend}</span>`;
      const ul = document.getElementById('graph-list');
      ul.innerHTML = Object.entries(r.graphs)
        .map(([name, path]) => `
          <li class="graph-item">
            <div class="graph-item-name">${name}</div>
            <div class="graph-item-path">${path}</div>
          </li>
        `)
        .join('');
    }

    async function post(url, body, outId) {
      const el = document.getElementById(outId);
      el.textContent = 'Running…';
      try {
        const res = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body),
        });
        el.textContent = fmt(await res.json());
      } catch (e) {
        el.textContent = String(e);
      }
    }

    function runSearch() {
      post('/api/search', { query: document.getElementById('search-q').value }, 'search-out');
    }

    function runRAG() {
      post('/api/rag', { question: document.getElementById('rag-q').value }, 'rag-out');
    }

    function runEmail() {
      post('/api/email', {
        author: document.getElementById('em-author').value,
        to: 'me@company.com',
        subject: document.getElementById('em-subject').value,
        email_thread: document.getElementById('em-body').value,
      }, 'em-out').then(loadMemory);
    }

    function run101() {
      post('/api/assistant', { message: document.getElementById('a101-q').value }, 'a101-out');
    }

    function runEval(dry) {
      post('/api/evals', { dry_run: dry }, 'eval-out');
    }

    async function loadMemory() {
      const r = await fetch('/api/memory').then(x => x.json());
      document.getElementById('mem-out').textContent =
        r.memories.length ? r.memories.join('\\n') : 'No memories saved yet.';
    }

    loadStatus();
    loadMemory();
  </script>
</body>
</html>
"""


def _extract_text(content) -> str:
    """Normalize string or Gemini block-list message content to plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(parts).strip()
    return str(content)


async def favicon(request: Request) -> Response:
    return Response(status_code=204)


async def index(request: Request) -> HTMLResponse:
    return HTMLResponse(INDEX_HTML)


async def api_status(request: Request) -> JSONResponse:
    graphs = {}
    if LANGGRAPH_JSON.exists():
        graphs = json.loads(LANGGRAPH_JSON.read_text(encoding="utf-8")).get("graphs", {})
    return JSONResponse({"ok": True, "provider": get_active_provider_info(), "graphs": graphs})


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
                "answer": out.get("answer"),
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
        last_msg = _extract_text(getattr(msgs[-1], "content", msgs[-1])) if msgs else None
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
        last_msg = _extract_text(getattr(msgs[-1], "content", msgs[-1])) if msgs else ""
        return JSONResponse({"response": last_msg})
    except Exception as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)


async def api_evals(request: Request) -> JSONResponse:
    data = await request.json()
    dry_run = bool(data.get("dry_run", True))
    return JSONResponse(run_evals(dry_run=dry_run))


async def api_memory(request: Request) -> JSONResponse:
    if not EMAIL_MEMORY_FILE.exists():
        return JSONResponse({"memories": []})
    try:
        memories = json.loads(EMAIL_MEMORY_FILE.read_text(encoding="utf-8"))
        return JSONResponse({"memories": memories if isinstance(memories, list) else []})
    except Exception:
        return JSONResponse({"memories": []})


app = Starlette(
    debug=False,
    routes=[
        Route("/", index),
        Route("/favicon.ico", favicon),
        Route("/api/status", api_status),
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
        f"Starting LangGraph® Hub on http://{host}:{port} | "
        f"LLM: {info['provider']} ({info['model']}) | Search: {info['search_backend']}"
    )
    uvicorn.run(app, host=host, port=port)
