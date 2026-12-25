# KRICHVORA — Brand Guidelines (Phase 1 Production Foundation)

**Status:** Strategic brand direction implemented; formal trademark & legal name clearance pending before commercial launch.  
**Product Category:** AI Workforce Platform  
**Brand Promise:** *"Turn complex work into coordinated intelligent execution."*

---

## 1. Logo System & Rules

Master assets live in [`brand/`](file:///c:/Users/CHIRAG/Desktop/chirag%20maoc/langgraph-101/brand) and are served live by `app.py` at `/brand/<file>`:

| Asset | Use Case |
|---|---|
| `krichvora-wordmark.svg` | Primary horizontal lockup (Geometric K + violet orbital + metallic silver wordmark) for dark headers, docs, and presentations |
| `krichvora-mark-dark.svg` | App icon, favicon, and square avatars on dark surfaces |
| `krichvora-mark-light.svg` | Print, light-surface documentation, and external decks |
| `krichvora-mark-mono.svg` | Single-color contexts, watermarks, embossing, and UI badges |

### Clear-Space & Minimum Sizes
- Maintain clear space around the symbol equal to at least **1/4** of the mark's height on all sides.
- Minimum digital width: **24 px** (symbol mark only), **140 px** (full horizontal wordmark).
- **Do NOT** add a star element.
- **Do NOT** attach the removed `"INTELLIGENCE. IN MOTION."` tagline.
- **Do NOT** append `®` or `™` claims until legal trademark clearance is documented.
- **Do NOT** recolor the orbital accent into rainbow/neon palettes or add excessive glow/particle effects.

---

## 2. Color Tokens (Defined in `brand-tokens.json`)

| Token | Hex / Value | Purpose |
|---|---|---|
| Primary Background | `#07080c` | Deep black/charcoal app foundation |
| Elevated Surface | `#0e1017` | Navigation, studio shell, cards |
| Interactive Surface | `#131620` | Panels, timeline items, tables |
| Metallic Silver Wordmark | `#f8fafc → #cbd5e1 → #94a3b8` | Wordmark and geometric K fill |
| Violet Orbital Accent | `#8b5cf6` (`#7c3aed` hover) | Orbital motif, active indicators, selective focus states |
| Supporting Text | `#f4f4f6` / `#cbd5e1` / `#94a3b8` | High-contrast readable hierarchy (WCAG AA compliant on `#07080c` / `#0e1017`) |

---

## 3. Product Naming Conventions

Internal backend graph IDs are preserved for API compatibility; user-facing labels follow KRICHVORA commercial naming:

| Internal Workflow ID | KRICHVORA Module Name | Purpose |
|---|---|---|
| `music_store` | **Customer Operations** | Account verification, memory recall, catalog & billing specialist routing |
| `research` | **Research & Synthesis** | Scope clarification, brief creation, parallel web research, cited report |
| `deep_agent` | **Strategy & Content** | Task planning, research delegation, writing skills, approval-gated file writes |
| `email` | **Executive Inbox** | Context recall, triage (Ignore / Notify / Respond), human review, drafted replies |
| `rag` | **Verified Q&A** | Retrieval, relevance grading, cited synthesis, grounding check |
| `assistant` | **General Assistant** | Connected tool-calling assistant for weather & preference lookups |

---

## 4. Voice & Messaging Rules
- Use clear, direct, outcome-oriented language focused on **completing work**, **verifying outputs**, **human oversight**, and **execution visibility**.
- Avoid exaggerated claims: *never* use *"fully autonomous business"*, *"zero errors"*, *"replaces every employee"*, or *"works with every tool"*.
- Never frame KRICHVORA as a college project, tutorial demo, or wrapper.
