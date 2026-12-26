"""Shared interactive 3D neon Tubes background for KRICHVORA.

Adapts the `threejs-components` TubesCursor WebGL effect cleanly across the
entire application (Access Gate, signed-in 9-view console, and public pages):
  - Fixed full-viewport canvas behind content (`pointer-events: none` so
    mobile scrolling, text selection, buttons, forms, and modals stay intact)
  - Brand-tuned initial violet / lavender / sky neon palette
  - Click any open non-interactive background space to shift tube & light colors
  - Animated CSS aurora fallback if WebGL/CDN is offline or blocked
  - Respects `prefers-reduced-motion: reduce` and persists toggle (`kv_tubes`)
"""

from __future__ import annotations

TUBES_CSS = r"""
    /* ---- Shared Interactive 3D Tubes Backdrop & Aurora Fallback ---- */
    :root {
      --neon-1: #8b5cf6;
      --neon-2: #c084fc;
      --neon-3: #38bdf8;
      --neon-1-soft: rgba(139, 92, 246, 0.22);
      --neon-2-soft: rgba(192, 132, 252, 0.16);
      --neon-3-soft: rgba(56, 189, 248, 0.14);
    }
    @keyframes tubes-aurora {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }
    .tubes-backdrop {
      position: fixed;
      inset: 0;
      z-index: 0;
      overflow: hidden;
      pointer-events: none;
      background-color: #07080c;
      background-image:
        radial-gradient(ellipse 56% 48% at 18% 24%, var(--neon-1-soft), transparent 72%),
        radial-gradient(ellipse 52% 46% at 84% 72%, var(--neon-2-soft), transparent 72%),
        radial-gradient(ellipse 50% 44% at 52% 48%, var(--neon-3-soft), transparent 74%);
      background-size: 160% 160%;
      animation: tubes-aurora 18s ease-in-out infinite;
    }
    .tubes-canvas {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      display: block;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.65s ease;
    }
    .tubes-canvas.ready { opacity: 0.44; }
    body.auth-locked .tubes-canvas.ready { opacity: 0.86; }
    body.tubes-off .tubes-canvas { opacity: 0 !important; }
    .tubes-scrim {
      position: fixed;
      inset: 0;
      z-index: 1;
      pointer-events: none;
      background: radial-gradient(
        circle at 50% 42%,
        rgba(7, 8, 12, 0.28) 0%,
        rgba(7, 8, 12, 0.56) 72%,
        rgba(7, 8, 12, 0.78) 100%
      );
      transition: background 0.35s ease;
    }
    body.auth-locked .tubes-scrim {
      background: radial-gradient(
        circle at 50% 42%,
        rgba(7, 8, 12, 0.12) 0%,
        rgba(7, 8, 12, 0.44) 76%,
        rgba(7, 8, 12, 0.72) 100%
      );
    }
    .tubes-hint {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 11.5px;
      color: #cbd5e1;
      padding: 4px 10px;
      border-radius: 9999px;
      border: 1px solid rgba(226, 232, 240, 0.16);
      background: rgba(11, 13, 20, 0.55);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
    }
    .tubes-swatches {
      display: inline-flex;
      align-items: center;
      gap: 3px;
    }
    .tubes-dot {
      width: 7px;
      height: 7px;
      border-radius: 9999px;
      display: inline-block;
      box-shadow: 0 0 6px currentColor;
    }
    @media (prefers-reduced-motion: reduce) {
      .tubes-backdrop { animation: none; }
    }
"""

TUBES_HTML = """  <div class="tubes-backdrop" id="tubes-backdrop" aria-hidden="true">
    <canvas id="tubes-canvas" class="tubes-canvas"></canvas>
  </div>
  <div class="tubes-scrim" aria-hidden="true"></div>"""

TUBES_SCRIPT = r"""  <script type="module">
    const TUBES_CDN_URL = "https://cdn.jsdelivr.net/npm/threejs-components@0.0.19/build/cursors/tubes1.min.js";
    const TUBES_PREF_KEY = "kv_tubes";
    const DEFAULT_TUBE_COLORS = ["#8b5cf6", "#c084fc", "#38bdf8"];
    const DEFAULT_LIGHT_COLORS = ["#a78bfa", "#38bdf8", "#f472b6", "#6366f1"];

    const hslToHex = (h, s, l) => {
      s /= 100;
      l /= 100;
      const k = (n) => (n + h / 30) % 12;
      const a = s * Math.min(l, 1 - l);
      const f = (n) => l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1)));
      const toHex = (x) => Math.round(x * 255).toString(16).padStart(2, "0");
      return `#${toHex(f(0))}${toHex(f(8))}${toHex(f(4))}`;
    };

    const randomNeonPalette = (count) => {
      const baseHue = Math.floor(Math.random() * 360);
      return Array.from({ length: count }, (_, idx) => {
        const hue = (baseHue + idx * Math.round(240 / Math.max(1, count)) + Math.floor(Math.random() * 26)) % 360;
        return hslToHex(hue, 84, 64);
      });
    };

    const hexToRgba = (hex, alpha) => {
      const clean = hex.replace("#", "");
      const n = parseInt(clean, 16);
      return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`;
    };

    const syncAuraVars = (colors) => {
      const root = document.documentElement;
      root.style.setProperty("--neon-1", colors[0]);
      root.style.setProperty("--neon-2", colors[1]);
      root.style.setProperty("--neon-3", colors[2]);
      root.style.setProperty("--neon-1-soft", hexToRgba(colors[0], 0.22));
      root.style.setProperty("--neon-2-soft", hexToRgba(colors[1], 0.16));
      root.style.setProperty("--neon-3-soft", hexToRgba(colors[2], 0.14));
      document.querySelectorAll("[data-tubes-swatches]").forEach((el) => {
        el.innerHTML = colors
          .map((c) => `<span class="tubes-dot" style="background:${c};color:${c}"></span>`)
          .join("");
      });
    };

    const prefersReduced = () =>
      Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

    const readEnabledPref = () => {
      const saved = localStorage.getItem(TUBES_PREF_KEY);
      if (saved === "off") return false;
      if (saved === "on") return true;
      return !prefersReduced();
    };

    let tubesApp = null;
    let tubesLoading = false;
    let tubesEnabled = readEnabledPref();

    const syncToggleButtons = () => {
      document.body.classList.toggle("tubes-off", !tubesEnabled);
      document.querySelectorAll("[data-tubes-toggle]").forEach((btn) => {
        btn.setAttribute("aria-pressed", String(tubesEnabled));
        btn.textContent = tubesEnabled ? "3D: On" : "3D: Off";
      });
    };

    const loadTubes = async () => {
      if (tubesApp || tubesLoading || !tubesEnabled) return;
      const canvas = document.getElementById("tubes-canvas");
      if (!canvas) return;
      tubesLoading = true;
      try {
        const mod = await import(TUBES_CDN_URL);
        const TubesCursor = mod?.default;
        if (typeof TubesCursor !== "function" || !tubesEnabled) return;
        tubesApp = TubesCursor(canvas, {
          tubes: {
            colors: DEFAULT_TUBE_COLORS,
            lights: {
              intensity: 150,
              colors: DEFAULT_LIGHT_COLORS,
            },
          },
        });
        canvas.classList.add("ready");
      } catch (err) {
        console.info("3D Tubes background unavailable; using aurora fallback.");
      } finally {
        tubesLoading = false;
      }
    };

    const randomizeColors = () => {
      if (!tubesEnabled) return;
      const tubeColors = randomNeonPalette(3);
      const lightColors = randomNeonPalette(4);
      syncAuraVars(tubeColors);
      try {
        if (tubesApp?.tubes) {
          tubesApp.tubes.setColors(tubeColors);
          tubesApp.tubes.setLightsColors(lightColors);
        }
      } catch {}
    };

    const setEnabled = (next) => {
      tubesEnabled = Boolean(next);
      localStorage.setItem(TUBES_PREF_KEY, tubesEnabled ? "on" : "off");
      syncToggleButtons();
      const canvas = document.getElementById("tubes-canvas");
      if (tubesEnabled) {
        if (tubesApp && canvas) canvas.classList.add("ready");
        else loadTubes();
      } else if (canvas) {
        canvas.classList.remove("ready");
      }
    };

    const INTERACTIVE_SELECTOR = [
      "a", "button", "input", "textarea", "select", "label", "summary", "pre", "code",
      ".card", ".access-card", ".doc-card", ".kpi", ".workbench", ".list-item",
      ".modal", ".inspector-drawer", ".user-popover", ".hero-panel", ".hero-banner",
      ".app-sidebar", ".topbar", ".table-wrap", ".faq-item", ".flow-card",
      ".tool-card", ".pillar-item", ".step-card", "[role='dialog']", "[role='button']", "[role='tab']"
    ].join(",");

    document.addEventListener("click", (ev) => {
      if (!tubesEnabled) return;
      if (ev.target && ev.target.closest && ev.target.closest(INTERACTIVE_SELECTOR)) return;
      randomizeColors();
    });

    window.__krichvoraTubes = {
      randomize: randomizeColors,
      setEnabled,
      toggle: () => setEnabled(!tubesEnabled),
      isEnabled: () => tubesEnabled,
    };

    syncAuraVars(DEFAULT_TUBE_COLORS);
    syncToggleButtons();
    if (tubesEnabled) loadTubes();
  </script>"""
