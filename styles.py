"""
styles.py — CSS and card HTML styles for HV Conference Portal
"""

# ── Main Gradio CSS (includes card styles — injected into page <head>) ────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;0,900;1,400&display=swap');

/* ═══════════════════════════════
   KEYFRAME ANIMATIONS
═══════════════════════════════ */
@keyframes fadeSlideUp {
  from { opacity: 0; transform: translateY(28px); }
  to   { opacity: 1; transform: translateY(0);    }
}
@keyframes cardIn {
  from { opacity: 0; transform: translateY(22px) scale(0.97); }
  to   { opacity: 1; transform: translateY(0)    scale(1);    }
}
@keyframes orbFloat1 {
  0%,100% { transform: translate(0,0)   scale(1);    }
  33%     { transform: translate(44px,-55px) scale(1.08); }
  66%     { transform: translate(-28px, 30px) scale(0.96); }
}
@keyframes orbFloat2 {
  0%,100% { transform: translate(0,0)  scale(1);    }
  40%     { transform: translate(-52px, 38px) scale(1.07); }
  70%     { transform: translate(32px,-22px) scale(1.1); }
}
@keyframes orbFloat3 {
  0%,100% { transform: translate(0,0); }
  50%     { transform: translate(28px,38px); }
}
@keyframes shimmer {
  0%   { left: -100%; }
  100% { left: 150%;  }
}
@keyframes pulse {
  0%,100% { opacity: 1; }
  50%     { opacity: 0.45; }
}
@keyframes borderPulse {
  0%,100% { opacity: 0.7; }
  50%     { opacity: 1;   }
}
@keyframes gradientFlow {
  0%,100% { background-position: 0%   50%; }
  50%     { background-position: 100% 50%; }
}
@keyframes statPop {
  from { opacity: 0; transform: translateY(10px) scale(0.9); }
  to   { opacity: 1; transform: translateY(0)   scale(1);   }
}
@keyframes scoringGlow {
  0%,100% { box-shadow: inset 3px 0 0 #00C48C, 0 0 8px rgba(0,196,140,0.1); }
  50%     { box-shadow: inset 3px 0 0 #00C48C, 0 0 18px rgba(0,196,140,0.25); }
}

/* ═══════════════════════════════
   GLOBAL RESET
═══════════════════════════════ */
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }

body, .gradio-container {
    font-family: 'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif !important;
    background: #09090F !important;
    color: #FFFFFF;
}
footer, .footer { display: none !important; }
.gradio-container {
    max-width: 100% !important;
    padding: 0 !important;
    margin: 0 auto !important;
}

/* Keep JS navigation textbox in DOM but visually hidden */
.conf-nav-hidden {
    position: absolute !important;
    width: 0 !important;
    height: 0 !important;
    overflow: hidden !important;
    opacity: 0 !important;
    pointer-events: none !important;
    margin: 0 !important;
    padding: 0 !important;
    border: 0 !important;
}
.conf-nav-hidden,
.conf-nav-hidden * {
    display: none !important;
}

/* ── Custom scrollbar ── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #09090F; }
::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #8B0000, #FFD700);
    border-radius: 4px;
}

/* ═══════════════════════════════
   HERO BACKGROUND ELEMENTS
═══════════════════════════════ */
.hero-wrap {
    position: relative;
    overflow: hidden;
    background: linear-gradient(165deg, #09090F 0%, #130E20 45%, #09090F 100%);
    border-bottom: 1px solid rgba(139,0,0,0.5);
}
.hero-grid {
    position: absolute; inset: 0; pointer-events: none;
    background-image:
        linear-gradient(rgba(255,215,0,0.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,215,0,0.025) 1px, transparent 1px);
    background-size: 52px 52px;
}
.hero-orb {
    position: absolute; border-radius: 50%;
    pointer-events: none; filter: blur(72px);
    will-change: transform;
}
.hero-orb-1 {
    width: 520px; height: 520px; top: -150px; left: -80px;
    background: radial-gradient(circle, rgba(139,0,0,0.32), transparent 70%);
    animation: orbFloat1 15s ease-in-out infinite;
}
.hero-orb-2 {
    width: 360px; height: 360px; bottom: -90px; right: 4%;
    background: radial-gradient(circle, rgba(255,215,0,0.1), transparent 70%);
    animation: orbFloat2 19s ease-in-out infinite;
}
.hero-orb-3 {
    width: 240px; height: 240px; top: 12%; right: 18%;
    background: radial-gradient(circle, rgba(91,63,240,0.15), transparent 70%);
    animation: orbFloat3 12s ease-in-out infinite;
}

/* ═══════════════════════════════
   MONTH NAV BAR
═══════════════════════════════ */
.month-nav {
    background: rgba(7, 7, 14, 0.96) !important;
    border-bottom: 1px solid rgba(139,0,0,0.45) !important;
    padding: 0 20px !important;
    overflow-x: auto !important;
    overflow-y: hidden !important;
    white-space: nowrap !important;
    scrollbar-width: thin !important;
    backdrop-filter: blur(14px) !important;
    -webkit-backdrop-filter: blur(14px) !important;
    position: sticky !important;
    top: 0 !important;
    z-index: 30 !important;
}
/* Flatten all wrappers inside the radio group */
.month-nav > div,
.month-nav .wrap,
.month-nav fieldset,
.month-nav .form,
.month-nav [data-testid="radio-group"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    gap: 0 !important;
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    margin: 0 !important;
    align-items: stretch !important;
}
/* Hide native radio inputs */
.month-nav label input[type="radio"] {
    position: absolute !important;
    opacity: 0 !important; width: 0 !important; height: 0 !important;
    pointer-events: none !important;
}
/* Style each label as a tab pill */
.month-nav label {
    display: inline-flex !important;
    align-items: center !important;
    cursor: pointer !important;
    flex-shrink: 0 !important;
}
.month-nav label span,
.month-nav label p {
    display: block !important;
    padding: 13px 15px !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-size: 0.8rem !important; font-weight: 600 !important;
    color: #A9B8DF !important;
    border-bottom: 3px solid transparent !important;
    transition: color 0.2s ease, border-color 0.2s ease, text-shadow 0.2s ease !important;
    white-space: nowrap !important;
    line-height: 1 !important; margin: 0 !important;
    letter-spacing: 0.15px !important;
}
.month-nav [role="radio"],
.month-nav button {
    color: #A9B8DF !important;
}
.month-nav label:hover span,
.month-nav label:hover p,
.month-nav [role="radio"]:hover,
.month-nav button:hover { color: #E5EDFF !important; }
.month-nav label:has(input:checked) span,
.month-nav label:has(input:checked) p {
    color: #FFD700 !important;
    border-bottom-color: #8B0000 !important;
    text-shadow: 0 0 16px rgba(255,215,0,0.4) !important;
}
.month-nav [role="radio"][aria-checked="true"],
.month-nav button[aria-pressed="true"] {
    color: #FFD700 !important;
    text-shadow: 0 0 16px rgba(255,215,0,0.4) !important;
}

/* ═══════════════════════════════
   SECTION WRAPPERS
═══════════════════════════════ */
.filter-wrap {
    background: rgba(14, 14, 26, 0.9) !important;
    backdrop-filter: blur(12px) !important;
    -webkit-backdrop-filter: blur(12px) !important;
    padding: 20px 32px 24px !important;
    border-bottom: 1px solid rgba(255,215,0,0.06) !important;
}
.results-wrap { padding: 28px 32px !important; background: #09090F !important; }
.register-wrap {
    background: linear-gradient(160deg, #0C0C1A 0%, #110D1F 100%) !important;
    padding: 48px 32px !important;
    border-top: 2px solid rgba(139,0,0,0.7) !important;
    position: relative !important; overflow: hidden !important;
}
.register-wrap::before {
    content: '';
    position: absolute; inset: 0; pointer-events: none;
    background:
        radial-gradient(ellipse at 15% 50%, rgba(139,0,0,0.07) 0%, transparent 60%),
        radial-gradient(ellipse at 85% 50%, rgba(255,215,0,0.04) 0%, transparent 60%);
}

/* ═══════════════════════════════
   BUTTONS
═══════════════════════════════ */
/* Search — gradient + shimmer sweep */
.btn-search button {
    background: linear-gradient(135deg, #8B0000 0%, #C41010 50%, #8B0000 100%) !important;
    background-size: 200% auto !important;
    color: #fff !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-weight: 700 !important; font-size: 0.95rem !important;
    border: none !important; border-radius: 10px !important;
    box-shadow: 0 4px 18px rgba(139,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.1) !important;
    transition: all 0.3s ease !important;
    min-height: 46px !important; cursor: pointer !important;
    position: relative !important; overflow: hidden !important;
}
.btn-search button::after {
    content: '' !important; position: absolute !important;
    top: 0 !important; left: -100% !important;
    width: 60% !important; height: 100% !important;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.18), transparent) !important;
    animation: shimmer 2.6s infinite !important;
}
.btn-search button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(139,0,0,0.7), inset 0 1px 0 rgba(255,255,255,0.15) !important;
    background-position: right center !important;
}

/* Reset */
.btn-reset button {
    background: rgba(139,0,0,0.07) !important;
    color: #FFD700 !important;
    font-family: 'Be Vietnam Pro', sans-serif !important; font-weight: 600 !important;
    border: 1px solid rgba(139,0,0,0.45) !important; border-radius: 10px !important;
    transition: all 0.25s ease !important;
    min-height: 46px !important; cursor: pointer !important;
}
.btn-reset button:hover {
    background: rgba(139,0,0,0.18) !important;
    border-color: rgba(255,215,0,0.5) !important;
    box-shadow: 0 0 14px rgba(255,215,0,0.12) !important;
    transform: translateY(-1px) !important;
}

/* Register — shimmer + glow */
.btn-register button {
    background: linear-gradient(135deg, #8B0000 0%, #B52020 60%, #8B0000 100%) !important;
    background-size: 200% auto !important;
    color: #fff !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-weight: 700 !important; font-size: 1.05rem !important;
    border: none !important; border-radius: 12px !important;
    box-shadow: 0 6px 22px rgba(139,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.1) !important;
    transition: all 0.3s ease !important; cursor: pointer !important;
    position: relative !important; overflow: hidden !important;
}
.btn-register button::after {
    content: '' !important; position: absolute !important;
    top: 0 !important; left: -100% !important;
    width: 60% !important; height: 100% !important;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.12), transparent) !important;
    animation: shimmer 3.2s infinite !important;
}
.btn-register button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 36px rgba(139,0,0,0.7), inset 0 1px 0 rgba(255,255,255,0.15) !important;
    background-position: right center !important;
}

/* ═══════════════════════════════
   FORM INPUTS
═══════════════════════════════ */
.dark-input label {
    color: #7080A8 !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-size: 0.78rem !important; font-weight: 600 !important;
    text-transform: uppercase !important; letter-spacing: 0.3px !important;
}
.dark-input input, .dark-input textarea {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,215,0,0.12) !important;
    color: #FFFFFF !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    border-radius: 10px !important; transition: all 0.2s ease !important;
}
.dark-input input:focus, .dark-input textarea:focus {
    border-color: rgba(255,215,0,0.4) !important;
    box-shadow: 0 0 0 3px rgba(255,215,0,0.07), 0 0 14px rgba(255,215,0,0.07) !important;
    background: rgba(255,255,255,0.05) !important; outline: none !important;
}

/* Dropdowns */
.dark-select label {
    color: #7080A8 !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-size: 0.78rem !important; font-weight: 600 !important;
    text-transform: uppercase !important; letter-spacing: 0.3px !important;
}
.dark-select .wrap, .dark-select .wrap-inner,
.dark-select input[type="text"], .dark-select .multiselect {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,215,0,0.12) !important;
    color: #FFFFFF !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    border-radius: 10px !important;
    position: relative !important;
    z-index: 60 !important;
}
.dark-select ul.options, .dark-select ul {
    background: #111120 !important;
    border: 1px solid rgba(255,215,0,0.15) !important;
    border-radius: 10px !important;
    position: relative !important;
    z-index: 65 !important;
}
.dark-select [role="listbox"] {
    z-index: 65 !important;
}
/* Keep dropdown menus opening below the input (disable auto flip-up). */
.dark-select ul.options.svelte-y6qw75,
.dark-select ul[role="listbox"].options,
.dark-select [role="listbox"].options {
    top: calc(100% + 6px) !important;
    bottom: auto !important;
}
.dark-select ul li { color: #FFFFFF !important; font-family: 'Be Vietnam Pro', sans-serif !important; }
.dark-select ul li:hover,
.dark-select ul li.highlighted { background: rgba(139,0,0,0.3) !important; }
.dark-select .token {
    background: rgba(139,0,0,0.7) !important; color: #fff !important;
    border-radius: 6px !important; font-family: 'Be Vietnam Pro', sans-serif !important;
}

/* Checkboxes */
.dark-check label, .dark-check span {
    color: #7080A8 !important;
    font-family: 'Be Vietnam Pro', sans-serif !important; font-size: 0.88rem !important;
}
.dark-check input[type="checkbox"] { accent-color: #8B0000 !important; }

/* Accordion */
.detail-acc > div > div > button {
    background: rgba(20,20,42,0.9) !important;
    border: 1px solid rgba(255,215,0,0.14) !important;
    border-radius: 12px !important; color: #FFD700 !important;
    font-family: 'Be Vietnam Pro', sans-serif !important; font-weight: 600 !important;
}

/* Success message */
.success-msg textarea {
    background: rgba(0,196,140,0.06) !important;
    border: 1px solid rgba(0,196,140,0.35) !important;
    color: #00C48C !important; border-radius: 12px !important;
    font-family: 'Be Vietnam Pro', sans-serif !important;
    font-weight: 500 !important; font-size: 0.95rem !important; text-align: center !important;
}
.success-msg label { display: none !important; }

/* ═══════════════════════════════
   CARD GRID
═══════════════════════════════ */
.conf-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 24px;
    padding: 4px 2px 8px;
}

.conf-card {
    background: linear-gradient(148deg, rgba(20,20,44,0.88) 0%, rgba(14,14,34,0.92) 100%);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(255,255,255,0.055);
    border-radius: 20px;
    padding: 22px;
    display: flex; flex-direction: column; gap: 13px;
    position: relative; overflow: hidden;
    /* Staggered entrance animation via --i CSS variable */
    animation: cardIn 0.42s ease both;
    animation-delay: calc(var(--i, 0) * 0.055s);
    transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
}
/* Animated gradient top border */
.conf-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #8B0000 0%, #FFD700 50%, #8B0000 100%);
    background-size: 200% 100%;
    animation: gradientFlow 4s ease infinite, borderPulse 3s ease infinite;
}
/* Inner shimmer on hover */
.conf-card::after {
    content: '';
    position: absolute; inset: 0; border-radius: 20px;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.045);
    pointer-events: none;
    transition: box-shadow 0.3s ease;
}
.conf-card:hover {
    transform: translateY(-7px);
    box-shadow:
        0 24px 64px rgba(0,0,0,0.55),
        0 0 0 1px rgba(255,215,0,0.14),
        0 0 44px rgba(139,0,0,0.13);
    border-color: rgba(255,215,0,0.13);
}
.conf-card:hover::after {
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,0.07),
        inset 0 -1px 0 rgba(255,215,0,0.04);
}

/* ── Badges ── */
.badge-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.contact-btn {
    display: inline-flex; align-items: center; gap: 4px;
    padding: 3px 10px; border-radius: 20px;
    font-size: 0.71rem; font-weight: 700;
    text-decoration: none; border: none; cursor: pointer;
    white-space: nowrap; color: #fff !important;
    letter-spacing: 0.15px;
    transition: filter 0.2s ease, transform 0.2s ease;
}
.contact-btn:hover { filter: brightness(1.22); transform: translateY(-1px); }
.badge-diem {
    background: linear-gradient(135deg, #00C48C, #00906A) !important;
    box-shadow: 0 2px 10px rgba(0,196,140,0.3) !important;
    animation: pulse 2.5s ease infinite !important;
}
.badge-urgent {
    background: linear-gradient(135deg, #C50000, #FF2D2D) !important;
    box-shadow: 0 2px 14px rgba(255,45,45,0.45) !important;
    animation: pulse 1.1s ease infinite !important;
}

/* ── Card typography ── */
.card-title {
    font-size: 0.97rem; font-weight: 800; color: #FFFFFF;
    line-height: 1.45; margin: 0; letter-spacing: -0.15px;
}
.card-en { font-size: 0.74rem; color: #9FB1DF; margin: 4px 0 0; font-style: italic; line-height: 1.4; }
.card-uni {
    font-size: 0.8rem; color: #C5D2F0; margin: 0;
    display: flex; align-items: center; gap: 6px; font-weight: 500;
}
.lv-pill {
    display: inline-block; padding: 3px 12px; border-radius: 20px;
    font-size: 0.72rem; font-weight: 700; letter-spacing: 0.15px;
}
.card-desc {
    font-size: 0.81rem; color: #B6C4E8; line-height: 1.6;
    display: -webkit-box; -webkit-line-clamp: 2;
    -webkit-box-orient: vertical; overflow: hidden;
}

/* ── Deadline box ── */
.deadline-box {
    background: rgba(255,255,255,0.022);
    border: 1px solid rgba(255,255,255,0.048);
    border-radius: 12px; padding: 12px 14px;
    display: flex; flex-direction: column; gap: 5px;
}
.dl-row {
    font-size: 0.79rem; color: #B5C2E8;
    display: flex; gap: 6px; align-items: baseline; flex-wrap: wrap;
}
.dl-row b { color: #BCC8E8; font-weight: 700; }
.dl-urgent  { color: #FF4444; font-weight: 700; font-size: 0.73rem; }
.dl-warning { color: #FF9040; font-weight: 700; font-size: 0.73rem; }
.dl-ok      { color: #4EC876; font-weight: 700; font-size: 0.73rem; }

/* ── Scoring box ── */
.scoring-box {
    background: rgba(0,196,140,0.048);
    border: 1px solid rgba(0,196,140,0.14);
    border-left: 3px solid #00C48C;
    border-radius: 0 12px 12px 0;
    padding: 12px 14px;
    display: flex; flex-direction: column; gap: 6px;
    animation: scoringGlow 3.5s ease infinite;
}
.sc-row {
    font-size: 0.79rem; color: #B7C4E8;
    display: flex; gap: 6px; align-items: baseline; flex-wrap: wrap;
}
.sc-row b { color: #BCC8E8; font-weight: 700; }
.di-section-title {
    font-size: 0.75rem; font-weight: 800; color: #00C48C;
    text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 2px;
}

/* ── Contact row ── */
.contact-row { display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }
.phi-free { color: #00C48C; font-size: 0.79rem; font-weight: 800; }
.phi-paid { color: #FFA040; font-size: 0.79rem; font-weight: 700; }

/* ── Card footer ── */
.card-footer-row {
    display: flex; justify-content: space-between; align-items: center;
    padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.048);
    font-size: 0.75rem; color: #8EA3D6; flex-wrap: wrap; gap: 4px;
}

/* ── Detail expand ── */
details.xct { margin-top: 4px; }
details.xct > summary {
    cursor: pointer; color: rgba(255,215,0,0.65);
    font-size: 0.81rem; font-weight: 700;
    padding: 8px 0 2px; list-style: none;
    display: flex; align-items: center; gap: 6px;
    transition: color 0.2s; letter-spacing: 0.15px;
}
details.xct > summary::-webkit-details-marker { display: none; }
details.xct > summary::before { content: '📋'; }
details.xct[open] > summary::before { content: '🔼'; }
details.xct > summary:hover { color: #FFD700; }
.detail-inner {
    background: rgba(255,255,255,0.018);
    border: 1px solid rgba(255,215,0,0.07);
    border-radius: 12px; padding: 14px; margin-top: 8px;
    display: flex; flex-direction: column; gap: 11px;
}
.di-section-title-dark {
    font-size: 0.75rem; font-weight: 800; color: rgba(255,215,0,0.75);
    text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 2px;
}
.di-row { font-size: 0.8rem; color: #B4C2E8; line-height: 1.65; }
.di-row b { color: #A8B4D4; }
.di-row a { color: #FFD700 !important; }
.submit-note {
    background: rgba(139,0,0,0.1);
    border: 1px solid rgba(139,0,0,0.25);
    border-left: 3px solid #8B0000;
    border-radius: 0 10px 10px 0;
    padding: 10px 13px;
    font-size: 0.77rem; color: #B07080; line-height: 1.55;
}
.submit-note b { color: #FFAABB; }

/* ── Empty state ── */
.empty-state {
    text-align: center; padding: 64px 20px;
    animation: fadeSlideUp 0.4s ease both;
}

/* ── View detail button ── */
.btn-view-detail {
    width: 100%; padding: 11px;
    background: linear-gradient(135deg, rgba(139,0,0,0.55), rgba(100,0,0,0.4));
    border: 1px solid rgba(139,0,0,0.5); border-radius: 12px;
    color: #FFD700 !important; font-weight: 700; font-size: 0.85rem;
    font-family: 'Be Vietnam Pro', sans-serif;
    cursor: pointer; letter-spacing: 0.15px;
    transition: all 0.25s ease; margin-top: 4px;
}
.btn-view-detail:hover {
    background: linear-gradient(135deg, rgba(139,0,0,0.9), rgba(160,10,10,0.8));
    transform: translateY(-2px);
    box-shadow: 0 6px 22px rgba(139,0,0,0.45);
}

/* ═══════════════════════════════
   SUMMARY POPUP
═══════════════════════════════ */
.conf-popup-backdrop {
    position: fixed;
    inset: 0;
    z-index: 3000;
    background: rgba(5, 5, 12, 0.74);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
}
.conf-popup-card {
    position: relative;
    width: min(860px, 96vw);
    max-height: 88vh;
    overflow: auto;
    border-radius: 18px;
    border: 1px solid rgba(255, 215, 0, 0.2);
    background: linear-gradient(165deg, #101026 0%, #0d0d1f 55%, #0a0a18 100%);
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6);
    padding: 20px 22px 18px;
}
.conf-popup-close {
    position: absolute;
    top: 10px;
    right: 12px;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    border: 1px solid rgba(255, 215, 0, 0.2);
    background: rgba(255, 255, 255, 0.04);
    color: #ffd700;
    font-size: 1.2rem;
    cursor: pointer;
}
.conf-popup-head {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 12px;
    padding-right: 40px;
}
.conf-popup-title {
    margin: 0;
    font-size: 1.25rem;
    line-height: 1.45;
    color: #fff;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.conf-popup-sub {
    margin: 6px 0 6px;
    font-size: 0.86rem;
    color: #C0CEF1;
    font-style: italic;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.conf-popup-org {
    margin: 0 0 14px;
    font-size: 0.84rem;
    color: #D5E0FA;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.conf-popup-main {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px 12px;
    margin-bottom: 12px;
}
.conf-popup-item {
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 10px;
    padding: 8px 10px;
    font-size: 0.81rem;
    color: #DFE7FB;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.conf-popup-desc {
    margin: 0;
    font-size: 0.86rem;
    color: #C5D3F2;
    line-height: 1.65;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.conf-popup-index {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 12px;
}
.conf-popup-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    margin-top: 16px;
}
.conf-popup-btn {
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 0.83rem;
    font-weight: 700;
    font-family: 'Be Vietnam Pro', sans-serif;
    cursor: pointer;
}
.conf-popup-btn-secondary {
    border: 1px solid rgba(255, 255, 255, 0.15);
    background: rgba(255, 255, 255, 0.05);
    color: #c8d4f2;
}
.conf-popup-btn-primary {
    border: 1px solid rgba(255, 215, 0, 0.25);
    background: linear-gradient(135deg, #8b0000, #c41010);
    color: #fff;
}

/* ═══════════════════════════════
   DETAIL PAGE
═══════════════════════════════ */
@keyframes dpHeroIn {
  from { opacity: 0; transform: scale(1.03); }
  to   { opacity: 1; transform: scale(1); }
}
@keyframes dpOrbPulse {
  0%,100% { opacity: 0.45; transform: translate(0,0) scale(1); }
  50%     { opacity: 0.75; transform: translate(18px,-22px) scale(1.1); }
}
@keyframes dpCardIn {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes scoringGlowPulse {
  0%,100% { box-shadow: 0 0 24px rgba(255,215,0,0.08), 0 0 0 1px rgba(255,215,0,0.12); }
  50%     { box-shadow: 0 0 48px rgba(255,215,0,0.18), 0 0 0 1px rgba(255,215,0,0.2); }
}

.detail-page {
    min-height: 100vh;
    background: #09090F;
    position: relative;
    padding-bottom: 80px;
}

/* Hero section */
.dp-hero {
    position: relative; min-height: 380px;
    display: flex; align-items: flex-end;
    overflow: hidden; padding: 0;
    background: linear-gradient(160deg, #0A060F 0%, #1A0815 40%, #080510 100%);
    border-bottom: 2px solid rgba(139,0,0,0.6);
    animation: dpHeroIn 0.5s ease both;
}
.dp-hero-grid {
    position: absolute; inset: 0; pointer-events: none;
    background-image:
        linear-gradient(rgba(255,215,0,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,215,0,0.03) 1px, transparent 1px);
    background-size: 48px 48px;
}
.dp-orb {
    position: absolute; border-radius: 50%;
    pointer-events: none; filter: blur(80px);
}
.dp-orb-1 {
    width: 600px; height: 600px; top: -220px; left: -100px;
    background: radial-gradient(circle, rgba(139,0,0,0.38), transparent 65%);
    animation: dpOrbPulse 14s ease-in-out infinite;
}
.dp-orb-2 {
    width: 400px; height: 400px; bottom: -120px; right: 5%;
    background: radial-gradient(circle, rgba(255,215,0,0.12), transparent 65%);
    animation: dpOrbPulse 18s ease-in-out infinite reverse;
}
.dp-orb-3 {
    width: 280px; height: 280px; top: 10%; right: 20%;
    background: radial-gradient(circle, rgba(91,63,240,0.18), transparent 65%);
    animation: dpOrbPulse 11s ease-in-out infinite 2s;
}
.dp-cfp-watermark {
    position: absolute; bottom: 16px; right: 28px;
    font-size: 5rem; font-weight: 900; letter-spacing: 6px;
    color: rgba(255,255,255,0.025); pointer-events: none;
    user-select: none; white-space: nowrap;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.dp-hero-inner {
    position: relative; z-index: 2;
    padding: 44px 48px 40px; max-width: 900px; width: 100%;
}
.dp-hero-has-img { min-height: 420px; }
.dp-hero-cfp-img {
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; object-position: center;
}
.dp-hero-overlay {
    position: absolute; inset: 0;
    background: linear-gradient(
        to right,
        rgba(5,4,14,0.92) 0%,
        rgba(10,6,18,0.80) 50%,
        rgba(5,4,14,0.55) 100%
    );
}
.dp-hero-badges { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 16px; }
.dp-hero-title {
    font-size: 1.95rem; font-weight: 900; color: #FFFFFF;
    margin: 0 0 8px; line-height: 1.35; letter-spacing: -0.3px;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.dp-hero-en {
    font-size: 0.92rem; color: #C0CEF1; margin: 0 0 12px;
    font-style: italic; font-family: 'Be Vietnam Pro', sans-serif;
}
.dp-hero-org {
    font-size: 0.88rem; color: #D4E0FA; margin: 0;
    font-family: 'Be Vietnam Pro', sans-serif;
}

/* Content grid */
.dp-content-grid {
    display: grid;
    grid-template-columns: 1fr 380px;
    gap: 24px;
    padding: 28px 32px;
    max-width: 1300px;
    margin: 0 auto;
}
.dp-main-col, .dp-side-col {
    display: flex; flex-direction: column; gap: 20px;
}
.dp-section-card {
    background: linear-gradient(148deg, rgba(18,18,38,0.9) 0%, rgba(13,13,30,0.95) 100%);
    border: 1px solid rgba(255,255,255,0.055);
    border-radius: 18px; padding: 24px;
    position: relative; overflow: hidden;
    animation: dpCardIn 0.4s ease both;
}
.dp-section-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #8B0000 0%, #FFD700 50%, #8B0000 100%);
    background-size: 200% 100%;
    animation: gradientFlow 5s ease infinite;
}
.dp-section-title {
    font-size: 0.92rem; font-weight: 800; color: #D0DAFF;
    margin: 0 0 18px; letter-spacing: 0.1px;
    font-family: 'Be Vietnam Pro', sans-serif;
    padding-bottom: 10px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.dp-desc-text {
    font-size: 0.9rem; color: #C0CEF1; line-height: 1.75; margin: 0;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.dp-meta-pills {
    display: flex; flex-wrap: wrap; gap: 8px;
    margin-top: 16px;
}
.dp-meta-pill {
    display: inline-flex; align-items: center;
    padding: 6px 10px;
    border-radius: 999px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.09);
    color: #A9B8DF;
    font-size: 0.76rem;
    font-weight: 700;
    font-family: 'Be Vietnam Pro', sans-serif;
}

/* Full detail facts */
.dp-facts-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
}
.dp-fact-item {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px;
    padding: 10px 12px;
}
.dp-fact-label {
    font-size: 0.72rem;
    font-weight: 700;
    color: #A1B4E2;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 4px;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.dp-fact-value {
    font-size: 0.86rem;
    font-weight: 600;
    color: #C8D4F0;
    line-height: 1.5;
    font-family: 'Be Vietnam Pro', sans-serif;
}

/* Publication/index block */
.dp-pub-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
}
.dp-pub-item {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 12px 14px;
}
.dp-pub-label {
    font-size: 0.73rem;
    font-weight: 700;
    color: #7080A8;
    text-transform: uppercase;
    letter-spacing: 0.3px;
    margin-bottom: 6px;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.dp-pub-value {
    font-size: 0.86rem;
    color: #C8D4F0;
    line-height: 1.5;
    font-family: 'Be Vietnam Pro', sans-serif;
}

/* Scoring section */
.dp-scoring-section {
    background: linear-gradient(148deg, rgba(255,215,0,0.035) 0%, rgba(139,0,0,0.04) 100%);
    border: 1px solid rgba(255,215,0,0.16);
    border-radius: 18px; padding: 24px;
    position: relative; overflow: hidden;
    animation: scoringGlowPulse 4s ease infinite, dpCardIn 0.45s ease both;
}
.dp-scoring-glow {
    position: absolute; top: -80px; right: -60px;
    width: 260px; height: 260px; border-radius: 50%;
    background: radial-gradient(circle, rgba(255,215,0,0.08), transparent 65%);
    pointer-events: none;
}
.dp-scoring-header {
    display: flex; align-items: center; gap: 10px; margin-bottom: 18px;
    padding-bottom: 12px; border-bottom: 1px solid rgba(255,215,0,0.12);
}
.dp-scoring-crown { font-size: 1.3rem; }
.dp-scoring-title { margin: 0 !important; border-bottom: none !important; padding-bottom: 0 !important; color: #FFD700 !important; }
.dp-scoring-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 14px;
}
.dp-scoring-item {
    background: rgba(255,215,0,0.03); border: 1px solid rgba(255,215,0,0.08);
    border-radius: 12px; padding: 12px 14px;
}
.dp-scoring-label {
    font-size: 0.72rem; color: #A0B3E0; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.4px; margin-bottom: 6px;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.dp-scoring-value {
    font-size: 0.88rem; color: #C8D4F0; font-weight: 600;
    font-family: 'Be Vietnam Pro', sans-serif; line-height: 1.45;
}
.dp-scoring-pts {
    font-size: 1.05rem !important; color: #FFD700 !important; font-weight: 800 !important;
}
.dp-index-row {
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    padding: 10px 0;
}

/* Deadline timeline */
.dp-dl-timeline { display: flex; flex-direction: column; gap: 0; }
.dp-dl-item {
    display: flex; align-items: flex-start; gap: 14px; padding: 14px 0;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    transition: background 0.2s;
}
.dp-dl-item:last-child { border-bottom: none; }
.dp-dl-past { opacity: 0.42; }
.dp-dl-dot {
    width: 12px; height: 12px; border-radius: 50%;
    flex-shrink: 0; margin-top: 4px;
}
.dp-dl-dot-dl-urgent  { background: #FF4444; box-shadow: 0 0 8px rgba(255,68,68,0.5); }
.dp-dl-dot-dl-warning { background: #FF9040; box-shadow: 0 0 8px rgba(255,144,64,0.4); }
.dp-dl-dot-dl-ok      { background: #4EC876; box-shadow: 0 0 8px rgba(78,200,118,0.35); }
.dp-dl-body { flex: 1; }
.dp-dl-icon-label {
    font-size: 0.8rem; color: #A8BAE6; font-weight: 600;
    font-family: 'Be Vietnam Pro', sans-serif; margin-bottom: 4px;
}
.dp-dl-date-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.dp-dl-date {
    font-size: 0.92rem; font-weight: 800; color: #C0CDE8;
    font-family: 'Be Vietnam Pro', sans-serif;
}
.dp-dl-tag {
    font-size: 0.73rem; font-weight: 700; padding: 2px 8px;
    border-radius: 20px;
}
.dp-dl-tag.dl-urgent  { background: rgba(255,68,68,0.15);  color: #FF4444; }
.dp-dl-tag.dl-warning { background: rgba(255,144,64,0.12); color: #FF9040; }
.dp-dl-tag.dl-ok      { background: rgba(78,200,118,0.1);  color: #4EC876; }

/* Quick info grid */
.dp-qi-grid { display: flex; flex-direction: column; gap: 10px; }
.dp-qi-item {
    display: flex; align-items: flex-start; gap: 12px;
    padding: 10px 12px; background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.045); border-radius: 10px;
}
.dp-qi-icon { font-size: 1.05rem; flex-shrink: 0; margin-top: 1px; }
.dp-qi-label { font-size: 0.72rem; color: #99ADE0; font-weight: 600;
    text-transform: uppercase; letter-spacing: 0.3px; margin-bottom: 3px;
    font-family: 'Be Vietnam Pro', sans-serif; }
.dp-qi-val { font-size: 0.88rem; color: #D4E0FA; font-weight: 600;
    font-family: 'Be Vietnam Pro', sans-serif; }

/* Contact cards */
.dp-contacts { display: flex; flex-direction: column; gap: 8px; }
.dp-contact-card {
    display: flex; align-items: center; gap: 12px; padding: 11px 14px;
    background: rgba(255,255,255,0.025); border: 1px solid rgba(255,255,255,0.045);
    border-radius: 12px; text-decoration: none !important;
    transition: all 0.22s ease; cursor: pointer;
    border-left: 3px solid var(--accent, #555);
}
.dp-contact-card:hover {
    background: rgba(255,255,255,0.048);
    transform: translateX(4px);
    box-shadow: 0 4px 18px rgba(0,0,0,0.3);
}
.dp-cc-icon { font-size: 1.1rem; flex-shrink: 0; }
.dp-cc-body { flex: 1; }
.dp-cc-name { font-size: 0.78rem; color: #AABBE6; font-weight: 700;
    font-family: 'Be Vietnam Pro', sans-serif; }
.dp-cc-detail { font-size: 0.82rem; color: #D2DFFA; font-family: 'Be Vietnam Pro', sans-serif; }
.dp-cc-arrow { color: #3A4870; font-size: 0.9rem; flex-shrink: 0; }

/* Submission steps */
.dp-steps { display: flex; flex-direction: column; gap: 0; }
.dp-step {
    display: flex; align-items: flex-start; gap: 16px;
    padding: 16px 0; border-bottom: 1px solid rgba(255,255,255,0.04);
}
.dp-step:last-child { border-bottom: none; }
.dp-step-num {
    width: 32px; height: 32px; border-radius: 50%;
    background: linear-gradient(135deg, #8B0000, #C41010);
    color: #fff; font-weight: 800; font-size: 0.85rem;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    box-shadow: 0 0 12px rgba(139,0,0,0.4);
}
.dp-step-body { flex: 1; }
.dp-step-title { font-size: 0.88rem; font-weight: 800; color: #C8D4F0;
    margin-bottom: 4px; font-family: 'Be Vietnam Pro', sans-serif; }
.dp-step-desc { font-size: 0.82rem; color: #B6C4E8; line-height: 1.6;
    font-family: 'Be Vietnam Pro', sans-serif; }
.dp-step-desc b { color: #A8B4D4; }

/* Floating back button */
.dp-float-back {
    position: fixed; bottom: 28px; left: 32px; z-index: 100;
    background: linear-gradient(135deg, #8B0000, #C41010);
    color: #FFD700 !important; font-weight: 700; font-size: 0.85rem;
    padding: 11px 20px; border-radius: 50px;
    cursor: pointer; font-family: 'Be Vietnam Pro', sans-serif;
    box-shadow: 0 6px 24px rgba(139,0,0,0.55);
    transition: all 0.25s ease;
    border: 1px solid rgba(255,215,0,0.3);
    animation: dpCardIn 0.35s ease both;
    user-select: none;
}
.dp-float-back:hover {
    transform: translateY(-2px) scale(1.04);
    box-shadow: 0 10px 36px rgba(139,0,0,0.7);
}

/* Card deadlines border */
.dp-card-deadlines {
    border-left: 3px solid rgba(255,144,64,0.55) !important;
}

/* ═══════════════════════════════
   RESPONSIVE
═══════════════════════════════ */
@media (max-width: 768px) {
    .filter-wrap { padding: 14px 16px 18px !important; }
    .results-wrap { padding: 16px !important; }
    .register-wrap { padding: 28px 16px !important; }
    .conf-grid { grid-template-columns: 1fr !important; }
    .month-nav { padding: 0 8px !important; }
    .month-nav label span,
    .month-nav label p { padding: 10px 9px !important; font-size: 0.73rem !important; }
    .dp-content-grid { grid-template-columns: 1fr !important; padding: 16px !important; }
    .dp-hero-inner { padding: 28px 20px 24px !important; }
    .dp-hero-title { font-size: 1.3rem !important; }
    .dp-scoring-grid { grid-template-columns: 1fr !important; }
    .dp-facts-grid { grid-template-columns: 1fr !important; }
    .dp-pub-grid { grid-template-columns: 1fr !important; }
    .conf-popup-main { grid-template-columns: 1fr !important; }
    .conf-popup-actions { justify-content: stretch !important; }
    .conf-popup-btn { flex: 1; }
    .dp-float-back { left: 50%; transform: translateX(-50%); bottom: 18px; }
    .dp-float-back:hover { transform: translateX(-50%) translateY(-2px); }
}
@media (max-width: 1024px) {
    .conf-grid { grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)) !important; }
    .dp-content-grid { grid-template-columns: 1fr 320px !important; }
}
"""

# Keep CARD_STYLE as empty string for backward compatibility
CARD_STYLE = ""
