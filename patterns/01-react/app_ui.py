"""Streamlit layout and ReAct trace HTML — not part of the agent logic."""

import html

import streamlit as st


def inject_theme():
    st.markdown(
        """
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
        <style>
          :root {
            --bg: #0f1117;
            --surface: #1a1d27;
            --surface2: #242836;
            --text: #e8eaef;
            --text-muted: #9ca3b8;
            --accent: #6366f1;
            --accent2: #8b5cf6;
            --green: #10b981;
            --cyan: #06b6d4;
            --border: rgba(255,255,255,0.08);
          }
          .stApp { background: var(--bg); }
          .block-container { max-width: 820px; padding-top: 1.5rem; }
          h1, h2, h3, h4, label, .stMarkdown p { font-family: 'Inter', sans-serif !important; }
          h1 { color: white !important; font-weight: 700 !important; }
          h2, h3 { color: #a5b4fc !important; }
          p, .stCaption { color: #d1d5e0 !important; }
          [data-testid="stSidebar"] {
            background: var(--surface) !important;
            border-right: 1px solid var(--border);
          }
          [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #c7d2fe !important; }
          .stTextInput input, .stTextArea textarea, .stSelectbox > div > div {
            background: var(--surface2) !important;
            color: var(--text) !important;
            border: 1px solid var(--border) !important;
            border-radius: 10px !important;
            font-family: 'Inter', sans-serif !important;
          }
          .stButton > button {
            background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            font-family: 'Inter', sans-serif !important;
            font-weight: 600 !important;
            padding: 0.6rem 1.5rem !important;
            width: 100%;
          }
          .stButton > button:hover {
            filter: brightness(1.1);
            border: none !important;
          }
          div[data-testid="stExpander"] {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
          }
          .hero-wrap {
            margin: -1rem -1rem 2rem;
            border-radius: 0 0 24px 24px;
            overflow: hidden;
            background: linear-gradient(135deg, rgba(99,102,241,0.35), rgba(139,92,246,0.25)),
                        linear-gradient(to top, #0f1117 0%, #1a1d27 100%);
            border: 1px solid var(--border);
            padding: 2.5rem 2rem 2rem;
          }
          .series-badge {
            display: inline-block;
            font-family: 'Inter', sans-serif;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            background: rgba(99,102,241,0.3);
            border: 1px solid rgba(99,102,241,0.5);
            color: #c7d2fe;
            padding: 6px 14px;
            border-radius: 20px;
            margin-bottom: 14px;
          }
          .hero-title {
            font-family: 'Inter', sans-serif;
            font-size: 2rem;
            font-weight: 700;
            color: white;
            margin: 0 0 8px;
            line-height: 1.2;
          }
          .hero-sub {
            font-family: 'Inter', sans-serif;
            font-size: 1rem;
            color: #c4b5fd;
            margin: 0;
          }
          .react-steps {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin: 1.5rem 0;
          }
          @media (max-width: 900px) { .react-steps { grid-template-columns: repeat(2, 1fr); } }
          .react-step {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 16px;
            font-family: 'Inter', sans-serif;
          }
          .react-step.s1 { border-top: 4px solid #818cf8; }
          .react-step.s2 { border-top: 4px solid #c084fc; }
          .react-step.s3 { border-top: 4px solid var(--cyan); }
          .react-step.s4 { border-top: 4px solid var(--green); }
          .step-label {
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 6px;
          }
          .react-step.s1 .step-label { color: #818cf8; }
          .react-step.s2 .step-label { color: #c084fc; }
          .react-step.s3 .step-label { color: var(--cyan); }
          .react-step.s4 .step-label { color: var(--green); }
          .react-step h4 { font-size: 0.9rem; color: white; margin: 0 0 6px; }
          .react-step p { font-size: 0.8rem; color: var(--text-muted); margin: 0; line-height: 1.4; }
          .panel {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 1.25rem 1.5rem;
            margin: 1rem 0;
          }
          .panel-title {
            font-family: 'Inter', sans-serif;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #a5b4fc;
            margin-bottom: 0.75rem;
          }
          .response-box {
            background: var(--surface2);
            border-left: 4px solid var(--green);
            border-radius: 0 12px 12px 0;
            padding: 1.25rem 1.5rem;
            color: #e0e7ff;
            font-family: 'Source Serif 4', Georgia, serif;
            font-size: 1.05rem;
            line-height: 1.7;
            margin-top: 0.5rem;
          }
          .trace-row {
            margin: 10px 0;
            padding: 12px 14px;
            border-radius: 10px;
            background: var(--surface2);
            border: 1px solid var(--border);
          }
          .trace-tag {
            display: inline-block;
            font-family: 'Inter', sans-serif;
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 0.07em;
            text-transform: uppercase;
            padding: 3px 8px;
            border-radius: 6px;
            margin-bottom: 8px;
          }
          .trace-question .trace-tag { background: rgba(99,102,241,0.25); color: #c7d2fe; }
          .trace-thought .trace-tag { background: rgba(129,140,248,0.2); color: #a5b4fc; }
          .trace-action .trace-tag { background: rgba(192,132,252,0.2); color: #e9d5ff; }
          .trace-obs .trace-tag { background: rgba(6,182,212,0.2); color: #67e8f9; }
          .trace-final .trace-tag { background: rgba(16,185,129,0.2); color: #6ee7b7; }
          .trace-loop {
            font-family: 'Inter', sans-serif;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #8b5cf6;
            margin: 16px 0 8px;
            text-align: center;
          }
          .trace-body {
            color: #d1d5e0;
            font-size: 0.9rem;
            line-height: 1.55;
            white-space: pre-wrap;
          }
          .trace-action .trace-body {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82rem;
            color: #67e8f9;
          }
          .trace-muted { color: var(--text-muted); font-style: italic; font-size: 0.85rem; }
          .tool-pill {
            display: inline-block;
            background: rgba(6,182,212,0.15);
            border: 1px solid rgba(6,182,212,0.35);
            color: #67e8f9;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.75rem;
            padding: 4px 10px;
            border-radius: 8px;
            margin: 4px 6px 4px 0;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero():
    st.markdown(
        """
        <div class="hero-wrap">
          <span class="series-badge">Pattern 01 · ReAct</span>
          <h1 class="hero-title">📈 Stock Research Agent</h1>
          <p class="hero-sub">Reason → Act → Observe — live prices + web search</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_react_steps():
    st.markdown(
        """
        <div class="react-steps">
          <div class="react-step s1">
            <div class="step-label">Step 1</div>
            <h4>Thought</h4>
            <p>Agent plans what info it needs</p>
          </div>
          <div class="react-step s2">
            <div class="step-label">Step 2</div>
            <h4>Action</h4>
            <p>Picks a tool to run</p>
          </div>
          <div class="react-step s3">
            <div class="step-label">Step 3</div>
            <h4>Observation</h4>
            <p>Reads tool output</p>
          </div>
          <div class="react-step s4">
            <div class="step-label">Step 4</div>
            <h4>Answer</h4>
            <p>Loops or responds to you</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _trace_row(kind: str, label: str, body: str) -> str:
    body_html = html.escape(body).replace("\n", "<br>") if body else ""
    if not body_html:
        body_html = '<span class="trace-muted">(no text — model went straight to tool call)</span>'
    return (
        f'<div class="trace-row trace-{kind}">'
        f'<div class="trace-tag">{label}</div>'
        f'<div class="trace-body">{body_html}</div></div>'
    )


def render_trace(question: str, intermediate_steps, output: str):
    blocks = [_trace_row("question", "① Question", question)]
    for i, (action, observation) in enumerate(intermediate_steps, 1):
        blocks.append(f'<div class="trace-loop">— ReAct loop {i} —</div>')
        thought = (action.log or "").strip() or "Agent chose to call a tool."
        blocks.append(_trace_row("thought", "② Thought", thought))
        blocks.append(_trace_row("action", "③ Action", f"{action.tool}({action.tool_input})"))
        obs = str(observation)
        if len(obs) > 600:
            obs = obs[:600] + "…"
        blocks.append(_trace_row("obs", "Observation", obs))
    blocks.append(_trace_row("final", "④ Final Answer", output))
    st.markdown(
        '<div class="panel"><div class="panel-title">ReAct cycle (live trace)</div>'
        + "".join(blocks)
        + "</div>",
        unsafe_allow_html=True,
    )


def render_final_answer(text: str):
    answer = html.escape(text).replace("\n", "<br>")
    st.markdown(
        f'<div class="panel">'
        f'<div class="panel-title">Final answer</div>'
        f'<div class="response-box">{answer}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
