"""
Streamlit UI for the Stock Research ReAct agent.

Read top to bottom: ① Tools → ② Agent → ③ UI run
LLM keys + factory: utils.py · page styling: app_ui.py

Run: streamlit run app.py
"""

import yfinance as yf
import streamlit as st

from langchain import hub
from langchain.tools import tool
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_tavily import TavilySearch

from app_ui import inject_theme, render_final_answer, render_hero, render_react_steps, render_trace
from utils import GEMINI_MODEL, LLM_PROVIDER, PROVIDER_INDEX, TAVILY_API_KEY, get_llm

# ---------------------------------------------------------------------------
# ① TOOLS — same as main.py
# ---------------------------------------------------------------------------

search_tool = TavilySearch(max_results=2)


@tool
def get_stock_price(ticker: str) -> str:
    """Fetch current stock price for a ticker: AAPL, TSLA, GOOGL, MSFT."""
    stock = yf.Ticker(ticker.upper())
    info = stock.info
    price = info.get("currentPrice") or info.get("regularMarketPrice")
    name = info.get("longName", ticker)
    currency = info.get("currency", "USD")
    change = info.get("regularMarketChangePercent", 0)
    if not price:
        return f"Could not fetch stock data for ticker: {ticker}"
    return (
        f"Company: {name}\nTicker: {ticker.upper()}\n"
        f"Current Price: {price} {currency}\nChange Today: {round(change, 2)}%"
    )


tools = [search_tool, get_stock_price]
react_prompt = hub.pull("hwchase17/react")


@st.cache_resource(show_spinner=False)
def build_agent_executor(provider: str):
    llm = get_llm(provider)
    agent = create_react_agent(llm=llm, tools=tools, prompt=react_prompt)
    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=False,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )

# ---------------------------------------------------------------------------
# ② PAGE — ask a question, run agent, show trace
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Stock Research Agent | ReAct",
    page_icon="📈",
    layout="centered",
    initial_sidebar_state="expanded",
)

inject_theme()
render_hero()
render_react_steps()

st.markdown(
    '<div class="panel"><div class="panel-title">Tools</div>'
    '<span class="tool-pill">get_stock_price</span>'
    '<span class="tool-pill">tavily_search</span></div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### ⚙️ Settings")
    llm_provider = st.selectbox(
        "LLM Provider",
        ["OpenAI", "Gemini", "Ollama"],
        index=PROVIDER_INDEX.get(LLM_PROVIDER, 0),
    )
    if llm_provider == "Gemini":
        st.caption(f"**Model:** `{GEMINI_MODEL}`")
    elif llm_provider == "Ollama":
        st.caption("Ollama must run locally · [ollama.ai](https://ollama.ai)")
    st.divider()
    st.markdown("**Try a query**")
    st.markdown(
        "- Tesla stock price + news\n"
        "- Apple overview\n"
        "- Compare NVDA vs AMD"
    )

st.markdown('<div class="panel-title">Your question</div>', unsafe_allow_html=True)
user_query = st.text_input(
    "Query",
    label_visibility="collapsed",
    placeholder="What is Tesla (TSLA) stock price and latest news?",
)

if st.button("Run Agent", type="primary", use_container_width=True):
    if not user_query:
        st.warning("Please enter a query")
    elif not TAVILY_API_KEY or TAVILY_API_KEY.lower().startswith("your-"):
        st.error("Missing TAVILY_API_KEY in .env")
    else:
        with st.spinner("Agent is thinking…"):
            try:
                result = build_agent_executor(llm_provider).invoke({"input": user_query})
                render_trace(
                    user_query,
                    result.get("intermediate_steps", []),
                    result["output"],
                )
                render_final_answer(result["output"])
            except Exception as e:
                err = str(e)
                if "429" in err or "RESOURCE_EXHAUSTED" in err or "quota" in err.lower():
                    st.error("Gemini free quota exceeded (too many requests per minute).")
                    st.markdown(
                        "**Free options:**\n"
                        "1. Wait ~1 minute, then try again\n"
                        "2. In `.env` set `GEMINI_MODEL=gemini-2.5-flash-lite`\n"
                        "3. Use **Ollama** in the sidebar — [ollama.ai](https://ollama.ai), `ollama pull llama3.2`"
                    )
                else:
                    st.error(err)
