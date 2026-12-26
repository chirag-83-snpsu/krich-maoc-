"""Public informational & legal pages for KRICHVORA (accessible without login).

Serves standalone HTML pages with zero ads, zero tracking scripts, and full
alignment with KRICHVORA's dark + violet visual system:
  - /privacy  — Privacy Policy grounded in actual codebase data flows
  - /terms    — Terms of Use
  - /contact  — Contact & Support (placeholders marked for owner review)
  - /about    — About & FAQ

Items the site owner should confirm or replace before public launch are marked
explicitly with [Needs review].
"""

from __future__ import annotations

import html

from ui_effects import TUBES_CSS, TUBES_HTML, TUBES_SCRIPT


def _review_badge(label: str = "Needs review") -> str:
    return f'<span class="review-tag">{html.escape(label)}</span>'


def _page_shell(title: str, active_path: str, subtitle: str, body_html: str) -> str:
    nav_items = [
        ("/about", "About & FAQ"),
        ("/privacy", "Privacy Policy"),
        ("/terms", "Terms"),
        ("/contact", "Contact"),
    ]
    footer_links = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == active_path else ""}>{html.escape(label)}</a>'
        for href, label in nav_items
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>{html.escape(title)} — KRICHVORA</title>
  <meta name="description" content="{html.escape(subtitle)}" />
  <link rel="icon" type="image/svg+xml" href="/brand/krichvora-mark-dark.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {{
      color-scheme: dark;
      --bg: #0b0d12;
      --surface: #12151e;
      --surface-2: #181c28;
      --border: rgba(226, 232, 240, 0.12);
      --border-strong: rgba(226, 232, 240, 0.24);
      --text: #f3f4f6;
      --text-2: #cbd5e1;
      --text-muted: #9aa4b2;
      --accent: #7c3aed;
      --accent-hover: #8b5cf6;
      --accent-soft: rgba(124, 58, 237, 0.16);
      --accent-text: #c4b5fd;
      --warn: #fbbf24;
      --warn-bg: rgba(217, 119, 6, 0.14);
      --warn-border: rgba(251, 191, 36, 0.38);
      --radius: 12px;
      --radius-sm: 8px;
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      min-height: 100vh;
      background: var(--bg);
      color: var(--text);
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      font-size: 15px;
      line-height: 1.65;
      overflow-x: hidden;
      -webkit-font-smoothing: antialiased;
    }}
    body {{ display: flex; flex-direction: column; }}
    :focus-visible {{ outline: 2px solid var(--accent-hover); outline-offset: 2px; }}
    a {{ color: var(--accent-text); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}

    .topbar {{
      position: relative;
      z-index: 2;
      background: rgba(14, 16, 23, 0.78);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--border);
      padding: 12px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .brand {{
      display: inline-flex;
      align-items: center;
      gap: 9px;
      color: var(--text);
      text-decoration: none;
    }}
    .brand:hover {{ text-decoration: none; }}
    .brand-name {{
      font-size: 14.5px;
      font-weight: 600;
      letter-spacing: 0.18em;
      text-transform: uppercase;
    }}
    .btn-link {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 8px 14px;
      border-radius: var(--radius-sm);
      background: var(--accent);
      color: #ffffff;
      font-size: 13.5px;
      font-weight: 500;
      text-decoration: none;
    }}
    .btn-link:hover {{ background: var(--accent-hover); text-decoration: none; }}

    main {{
      position: relative;
      z-index: 2;
      flex: 1;
      width: 100%;
      max-width: 820px;
      margin: 0 auto;
      padding: 36px 20px 56px;
    }}
    .page-title {{
      margin: 0 0 8px;
      font-size: clamp(26px, 4vw, 34px);
      font-weight: 600;
      letter-spacing: -0.02em;
      line-height: 1.18;
    }}
    .page-sub {{
      margin: 0 0 24px;
      color: var(--text-muted);
      font-size: 15px;
    }}
    .doc-card {{
      background: rgba(14, 16, 23, 0.80);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid rgba(226, 232, 240, 0.14);
      border-radius: var(--radius);
      padding: 28px;
      box-shadow: 0 18px 48px rgba(0, 0, 0, 0.42);
    }}
    h2 {{
      margin: 28px 0 10px;
      font-size: 18px;
      font-weight: 600;
      color: var(--text);
      letter-spacing: -0.01em;
    }}
    .doc-card h2:first-child {{ margin-top: 0; }}
    h3 {{
      margin: 18px 0 6px;
      font-size: 15px;
      font-weight: 600;
      color: var(--text);
    }}
    p {{ margin: 0 0 12px; color: var(--text-2); }}
    ul {{ margin: 0 0 14px; padding-left: 20px; color: var(--text-2); }}
    li {{ margin: 6px 0; }}
    code {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 5px;
      padding: 1px 6px;
      font-size: 13px;
      color: var(--text);
    }}

    .table-wrap {{
      overflow-x: auto;
      margin: 12px 0 18px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      scrollbar-color: #3a4152 #12151e;
      scrollbar-width: thin;
    }}
    table {{ width: 100%; border-collapse: collapse; min-width: 520px; }}
    th, td {{
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      font-size: 13.5px;
      vertical-align: top;
      color: var(--text-2);
    }}
    th {{
      background: var(--surface-2);
      color: var(--text-muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}
    tr:last-child td {{ border-bottom: none; }}

    .review-box {{
      background: var(--warn-bg);
      border: 1px solid var(--warn-border);
      border-radius: var(--radius-sm);
      padding: 14px 16px;
      margin: 0 0 22px;
      color: var(--text);
      font-size: 13.5px;
    }}
    .review-box strong {{ color: var(--warn); }}
    .review-tag {{
      display: inline-block;
      margin-left: 4px;
      padding: 1px 7px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 600;
      vertical-align: middle;
      background: var(--warn-bg);
      border: 1px solid var(--warn-border);
      color: var(--warn);
      white-space: nowrap;
    }}
    .faq-item {{
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 14px 16px;
      margin-bottom: 10px;
      background: rgba(11, 13, 18, 0.72);
    }}
    .faq-item summary {{
      cursor: pointer;
      font-weight: 600;
      color: var(--text);
      font-size: 14.5px;
      list-style-position: inside;
    }}
    .faq-item p {{ margin: 10px 0 0; font-size: 14px; }}
    .note-box {{
      background: var(--accent-soft);
      border: 1px solid rgba(139, 92, 246, 0.35);
      border-radius: var(--radius-sm);
      padding: 14px 16px;
      margin: 14px 0;
      font-size: 14px;
      color: var(--text);
    }}

    .site-footer {{
      position: relative;
      z-index: 2;
      border-top: 1px solid var(--border);
      background: rgba(14, 16, 23, 0.80);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      padding: 16px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      font-size: 13px;
      color: var(--text-muted);
    }}
    .btn-ghost-sm {{
      background: rgba(24, 28, 40, 0.65);
      color: var(--text-2);
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-sm);
      padding: 6px 10px;
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 500;
      cursor: pointer;
    }}
    .btn-ghost-sm:hover {{ color: var(--text); border-color: var(--accent-hover); }}
    .footer-links {{
      display: flex;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
    }}
    .footer-links a {{ color: var(--text-2); text-decoration: none; }}
    .footer-links a:hover {{ color: var(--text); text-decoration: underline; }}
    .footer-links a[aria-current="page"] {{ color: var(--accent-text); font-weight: 500; }}

    @media (max-width: 640px) {{
      .doc-card {{ padding: 20px; }}
      main {{ padding: 24px 14px 44px; }}
      .topbar {{ padding: 10px 14px; }}
      .site-footer {{ padding: 14px; flex-direction: column; align-items: flex-start; }}
    }}
{TUBES_CSS}
  </style>
</head>
<body>
{TUBES_HTML}
  <header class="topbar">
    <a href="/" class="brand">
      <img src="/brand/krichvora-mark-dark.svg" alt="" width="24" height="24" />
      <span class="brand-name">KRICHVORA</span>
    </a>
    <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
      <button type="button" class="btn-ghost-sm" data-tubes-toggle aria-pressed="true" onclick="window.__krichvoraTubes && window.__krichvoraTubes.toggle()">3D: On</button>
      <a href="/" class="btn-link">Sign in / Open app</a>
    </div>
  </header>

  <main>
    <h1 class="page-title">{html.escape(title)}</h1>
    <p class="page-sub">{html.escape(subtitle)}</p>
    <article class="doc-card">
      {body_html}
    </article>
  </main>

  <footer class="site-footer" aria-label="Footer">
    <span>KRICHVORA &middot; No ads</span>
    <nav class="footer-links" aria-label="Information pages">
      {footer_links}
    </nav>
  </footer>
{TUBES_SCRIPT}
</body>
</html>
"""


def render_privacy_page() -> str:
    body = f"""
    <div class="review-box">
      <strong>Owner review checklist:</strong> This draft reflects what the current KRICHVORA source code actually stores and transmits. Items marked {_review_badge()} need your legal entity, real contact email, retention rules, or deployment-specific confirmation before public launch.
    </div>

    <p><strong>Last updated:</strong> [Add effective date] {_review_badge()}</p>
    <p><strong>Operator:</strong> [Add legal name / business entity and country] {_review_badge()}</p>
    <p>KRICHVORA is an AI workforce web application that contains <strong>no ads, no ad networks, and no behavioral tracking scripts</strong>.</p>

    <h2>1. Information We Store</h2>
    <p>When you register or use KRICHVORA, the application stores the following records in its server-side SQLite database:</p>
    <ul>
      <li><strong>Account information:</strong> your name, email address, account creation timestamp, and a salted <code>scrypt</code> password hash (plaintext passwords are never stored). If you choose optional Sign in with Google (when enabled), KRICHVORA stores your Google account identifier (<code>sub</code>), email address, display name, and sign-in timestamps in <code>oauth_accounts</code> (no Google password or extra scopes).</li>
      <li><strong>Session tokens:</strong> random sign-in tokens stored server-side with a 7-day expiration. Signing out deletes the session token from the server immediately.</li>
      <li><strong>Workspace &amp; team records:</strong> workspace names and types, member names, member email addresses, roles, and active/disabled tool settings.</li>
      <li><strong>Content you submit:</strong> task objectives, chosen output formats, generated results, approval notes, custom agent names/instructions, uploaded or pasted knowledge documents (plus indexed text chunks), saved workspace preference notes, and estimated token/cost figures.</li>
      <li><strong>Activity &amp; audit logs:</strong> actor email, role, action type, affected resource identifier, and timestamp for key workspace events (such as adding documents, changing roles, approving tasks, or revoking integrations).</li>
      <li><strong>Temporary in-memory state:</strong> while the server process is running, multi-agent workflow state and checkpoints may be kept in server memory, scoped by workspace.</li>
    </ul>

    <h2>2. Browser Storage &amp; Cookies</h2>
    <ul>
      <li><strong>Local storage:</strong> KRICHVORA stores only three functional keys in your browser: <code>kv_token</code> (your active session token), <code>kv_ws</code> (your last selected workspace ID), and <code>kv_tubes</code> (your optional 3D background on/off preference). Signing out removes session and workspace keys.</li>
      <li><strong>Cookies &amp; ads:</strong> KRICHVORA runs <strong>no analytics scripts</strong> and displays <strong>no advertisements</strong>. For standard email/password sign-in, no cookies are set. If optional Sign in with Google is enabled and used, short-lived, single-use <code>HttpOnly</code>, <code>SameSite=Lax</code> cookies (<code>kv_oauth_state</code>, <code>kv_oauth_handoff</code>, and <code>kv_google_link</code>) are used strictly to protect the sign-in and account-linking flow (60 seconds to 10 minutes) and cleared immediately after use.</li>
    </ul>

    <h2>3. Third Parties That May Receive Data</h2>
    <p>Depending on how the server is configured and which workspace tools are enabled, parts of your request may be sent to the following external services:</p>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>Third party</th><th>When it is contacted</th><th>What data is sent</th></tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Google OAuth / Sign-In</strong><br />(<code>accounts.google.com</code>, <code>oauth2.googleapis.com</code>)</td>
            <td>Only if configured by the operator and you click <em>Continue with Google</em></td>
            <td>Standard OAuth 2.0 authorization code exchange using only <code>openid</code>, <code>email</code>, and <code>profile</code> scopes to verify your identity (<code>sub</code>, verified email, and display name). {_review_badge("Confirm enabled/disabled")}</td>
          </tr>
          <tr>
            <td><strong>Google Fonts</strong><br />(<code>fonts.googleapis.com</code>, <code>fonts.gstatic.com</code>)</td>
            <td>When loading the web app interface in your browser</td>
            <td>Standard browser request details (such as IP address and browser user-agent) to fetch the Inter font. {_review_badge("Self-host?")}</td>
          </tr>
          <tr>
            <td><strong>jsDelivr CDN</strong><br />(<code>cdn.jsdelivr.net</code>)</td>
            <td>When the optional 3D Tubes background is enabled (skipped when reduced motion is active or turned off)</td>
            <td>Standard browser request details to fetch the <code>threejs-components</code> interactive visual script. {_review_badge("Self-host?")}</td>
          </tr>
          <tr>
            <td><strong>AI model provider</strong><br />(whichever key is configured: Google Gemini, Groq, OpenRouter, OpenAI, Anthropic — or local Ollama)</td>
            <td>When you run a task or agent workflow</td>
            <td>Your task text, agent instructions, retrieved excerpts from workspace documents, and relevant search snippets. OpenRouter requests also include the project repository URL in the <code>HTTP-Referer</code> header. Provider data retention/training terms depend on whether free or paid API tiers are used. {_review_badge("Confirm active provider")}</td>
          </tr>
          <tr>
            <td><strong>Web search</strong><br />(DuckDuckGo &amp; Wikipedia by default; Tavily only if <code>TAVILY_API_KEY</code> is set)</td>
            <td>When a task searches the web and <em>Web search</em> is enabled in Settings &rarr; Integrations</td>
            <td>Search query terms derived from your task.</td>
          </tr>
          <tr>
            <td><strong>Public research &amp; live feeds</strong><br />(arXiv, OpenAlex, Europe PMC, Hacker News, World Bank, SEC EDGAR, Open-Meteo, or RSS/Atom URLs you provide)</td>
            <td>When relevant connectors are triggered and enabled in workspace settings</td>
            <td>Query keywords, tickers/indicators, coordinates, or requested public feed URLs. Requests include a project <code>User-Agent</code> header containing a placeholder contact address. {_review_badge("Replace placeholder email")}</td>
          </tr>
          <tr>
            <td><strong>LangSmith</strong><br />(off by default)</td>
            <td>Only if the server operator sets <code>LANGSMITH_TRACING=true</code> and supplies an API key</td>
            <td>Execution traces of prompts and outputs for debugging. {_review_badge("Confirm disabled/enabled")}</td>
          </tr>
          <tr>
            <td><strong>Hosting provider</strong><br />(deployment config references Render)</td>
            <td>Whenever you visit or use the hosted website</td>
            <td>Standard server and network logs (such as IP address, timestamp, and requested path). {_review_badge("Confirm host")}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p>When you run a local model via <strong>Ollama</strong> on the same host, prompts are processed locally instead of being sent to a cloud AI provider.</p>

    <h2>4. Workspace Isolation &amp; Security</h2>
    <p>KRICHVORA isolates workspaces so members only access documents, tasks, members, and history belonging to workspaces they have joined. Passwords are hashed using <code>scrypt</code>, API routes require authentication by default, and baseline security headers (<code>X-Content-Type-Options</code>, <code>X-Frame-Options</code>, <code>Referrer-Policy</code>, <code>Permissions-Policy</code>) are applied to responses. No internet service can guarantee absolute security, so avoid pasting highly sensitive secrets, passwords, or regulated personal data unless your deployment operator confirms appropriate controls.</p>

    <h2>5. Data Retention &amp; Deletion</h2>
    <ul>
      <li>Workspace owners and managers can remove documents, delete custom agents, revoke integrations, and remove members inside the app.</li>
      <li>The current codebase <strong>does not automatically purge</strong> saved tasks, audit logs, or expired session records on a schedule. {_review_badge("Define retention period")}</li>
      <li>A self-service full account-deletion button is not yet implemented in the app. {_review_badge("Define deletion request process")}</li>
    </ul>

    <h2>6. Your Rights &amp; Contact</h2>
    <p>Depending on where you live, you may have rights to access, correct, export, or delete your personal information. To make a privacy request, please contact:</p>
    <p>[Add verified privacy contact email &amp; postal address if legally required] {_review_badge()}</p>
    """
    return _page_shell(
        "Privacy Policy",
        "/privacy",
        "How KRICHVORA handles your account, workspace data, and third-party requests.",
        body,
    )


def render_terms_page() -> str:
    body = f"""
    <div class="review-box">
      <strong>Owner review checklist:</strong> These plain-English terms are a starting draft. Have a qualified advisor confirm governing law, liability limits, age requirement, and any commercial terms marked {_review_badge()} before launch.
    </div>

    <p><strong>Last updated:</strong> [Add effective date] {_review_badge()}</p>
    <p><strong>Service operator:</strong> [Add legal name / business entity] {_review_badge()}</p>

    <h2>1. Using KRICHVORA</h2>
    <p>KRICHVORA provides software tools that help users organize tasks, run AI-assisted workflows, manage workspace documents, and review results before taking action. By creating an account or using the service, you agree to these terms.</p>

    <h2>2. Your Account &amp; Workspaces</h2>
    <ul>
      <li>You are responsible for keeping your sign-in credentials secure and for activity that occurs under your account.</li>
      <li>Workspace owners and admins control who can join their workspace, which roles members receive, and which integrations remain enabled.</li>
      <li>Minimum age to use the service: [Confirm minimum age, e.g., 13+ or 18+] {_review_badge()}</li>
    </ul>

    <h2>3. AI-Generated Outputs &amp; Human Review</h2>
    <p>Outputs are produced automatically with help from AI models and optional public web or document sources. <strong>AI outputs can be incomplete, outdated, or wrong.</strong> You are responsible for reviewing results, verifying facts, and approving important actions before relying on or sharing them.</p>

    <h2>4. Acceptable Use</h2>
    <p>You agree not to use KRICHVORA to:</p>
    <ul>
      <li>Break any applicable law or infringe another person's rights or privacy.</li>
      <li>Attempt to bypass authentication, probe other users' workspaces, or interfere with the service or third-party websites.</li>
      <li>Upload malicious code or content you do not have permission to process.</li>
    </ul>

    <h2>5. Third-Party Services</h2>
    <p>When configured by the operator, KRICHVORA interacts with external AI providers and public data sources (described in the <a href="/privacy">Privacy Policy</a>). Those services have their own terms and availability limits.</p>

    <h2>6. Your Content</h2>
    <p>You retain ownership of the documents, tasks, and materials you submit to your workspace. You give KRICHVORA permission to store and process them solely to run the features you request. {_review_badge("Confirm license wording")}</p>

    <h2>7. No Ads, Service Changes &amp; Disclaimers</h2>
    <p>KRICHVORA does not show advertisements. Features may change, be paused, or be discontinued over time. To the extent permitted by law, the service is provided &ldquo;as is&rdquo; without warranties of uninterrupted availability, accuracy, or fitness for a specific purpose. {_review_badge("Confirm warranty & liability clause")}</p>

    <h2>8. Governing Law &amp; Contact</h2>
    <p>Governing law and dispute venue: [Add country / state jurisdiction] {_review_badge()}</p>
    <p>Questions about these terms? Reach us via our <a href="/contact">Contact page</a>.</p>
    """
    return _page_shell(
        "Terms of Use",
        "/terms",
        "Rules and expectations for using KRICHVORA.",
        body,
    )


def render_contact_page() -> str:
    body = f"""
    <div class="review-box">
      <strong>Owner review checklist:</strong> No verified public support email or address exists in this repository yet (only internal placeholder addresses). Replace the marked fields below before publishing.
    </div>

    <h2>Support &amp; General Inquiries</h2>
    <p>Have a question about using KRICHVORA, reporting a bug, or requesting access help?</p>
    <ul>
      <li><strong>Email:</strong> [Add your real support email address] {_review_badge()}</li>
      <li><strong>Response time:</strong> [Add expected reply window, e.g., within 2 business days] {_review_badge()}</li>
    </ul>

    <h2>Privacy &amp; Data Requests</h2>
    <p>To request information about your stored data or ask for account removal:</p>
    <ul>
      <li><strong>Privacy email:</strong> [Add your privacy contact email] {_review_badge()}</li>
      <li><strong>Workspace data:</strong> Signed-in workspace owners and managers can remove documents, delete custom agents, and revoke integrations directly inside the app.</li>
    </ul>

    <h2>Security Reports</h2>
    <p>If you discover a security issue, please report it privately rather than posting it publicly.</p>
    <ul>
      <li><strong>Security email:</strong> [Add security contact email] {_review_badge()}</li>
    </ul>

    <h2>Project Repository</h2>
    <p>Source code reference: <a href="https://github.com/chirag-83-snpsu/krich-maoc-" target="_blank" rel="noopener noreferrer">github.com/chirag-83-snpsu/krich-maoc-</a> {_review_badge("Keep public link?")}</p>

    <h2>Operator Details</h2>
    <p>[Add operator / company name and mailing address if required by your jurisdiction] {_review_badge()}</p>
    """
    return _page_shell(
        "Contact",
        "/contact",
        "How to reach the KRICHVORA team for support, privacy, or security questions.",
        body,
    )


def render_about_faq_page() -> str:
    body = f"""
    <h2>What is KRICHVORA?</h2>
    <p>KRICHVORA is an AI workforce platform built around one simple workflow: <strong>describe a task, watch specialized agents work through it, review and approve key steps, and take away a finished result.</strong></p>
    <div class="note-box">
      Every workspace keeps its own documents, custom agents, members, and task history separated from other workspaces. No ads are shown anywhere in the product.
    </div>

    <h2>Frequently Asked Questions</h2>

    <details class="faq-item" open>
      <summary>Is KRICHVORA free to run?</summary>
      <p>KRICHVORA supports free-tier AI providers (such as Google Gemini, Groq, OpenRouter free models, or local Ollama) and free public search (DuckDuckGo and Wikipedia). {_review_badge("Confirm your hosted pricing/limits")}</p>
    </details>

    <details class="faq-item">
      <summary>Are there any ads or tracking pixels?</summary>
      <p>No. KRICHVORA does not show advertisements, sell ad space, or load advertising/analytics tracking scripts.</p>
    </details>

    <details class="faq-item">
      <summary>Who can see my workspace documents and task history?</summary>
      <p>Only signed-in members of your workspace can access its documents, tasks, members, and history. Separate workspaces cannot read each other's data.</p>
    </details>

    <details class="faq-item">
      <summary>Do AI agents send emails or take risky actions automatically?</summary>
      <p>No. Tasks that trigger sensitive actions — or where you turn on approval under <em>Advanced options</em> — pause so a permitted team member can approve, edit, or reject the result before completion.</p>
    </details>

    <details class="faq-item">
      <summary>Can I export my results?</summary>
      <p>Yes. Finished tasks can be copied straight to your clipboard or exported as Markdown (<code>.md</code>), plain text (<code>.txt</code>), or JSON (<code>.json</code>).</p>
    </details>

    <details class="faq-item">
      <summary>Where does my data go when I run a task?</summary>
      <p>Task text and relevant workspace excerpts are sent only to the configured AI provider (and public search/data sources when enabled). Full details are listed on our <a href="/privacy">Privacy Policy</a> page.</p>
    </details>

    <details class="faq-item">
      <summary>Can I trust AI outputs without checking them?</summary>
      <p>No. Always review generated outputs, especially for business, legal, medical, or financial decisions. AI tools can occasionally miss details or make mistakes.</p>
    </details>

    <details class="faq-item">
      <summary>How do I get help or ask a question?</summary>
      <p>Visit our <a href="/contact">Contact page</a> for support and privacy contact details.</p>
    </details>
    """
    return _page_shell(
        "About & FAQ",
        "/about",
        "What KRICHVORA does and answers to common questions.",
        body,
    )
