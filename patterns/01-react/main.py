"""
Stock Research Agent — ReAct (Reason + Act).

Read top to bottom: ① Tools → ② LLM → ③ Agent → ④ Run
Wiring (API keys, trace printer): utils.py

Run: python main.py
"""

import yfinance as yf

from langchain import hub
from langchain.tools import tool
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_tavily import TavilySearch

from utils import (
    GEMINI_MODEL,
    LLM_PROVIDER,
    get_llm,
    print_react_trace,
    validate_cli_env,
)

validate_cli_env()

# ---------------------------------------------------------------------------
# ① TOOLS — what the agent can call (Tavily = news, yfinance = live price)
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
        f"Company: {name}\n"
        f"Ticker: {ticker.upper()}\n"
        f"Current Price: {price} {currency}\n"
        f"Change Today: {round(change, 2)}%"
    )


tools = [search_tool, get_stock_price]

# ---------------------------------------------------------------------------
# ② LLM — brain (provider from .env: openai | gemini | ollama)
# ---------------------------------------------------------------------------

llm = get_llm()

# ---------------------------------------------------------------------------
# ③ REACT AGENT — prompt + planner + loop runner
# ---------------------------------------------------------------------------

prompt = hub.pull("hwchase17/react")

agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    return_intermediate_steps=True,
)

# ---------------------------------------------------------------------------
# ④ RUN — one question in, answer + trace out
# ---------------------------------------------------------------------------

if LLM_PROVIDER == "gemini":
    print(f"Using LLM provider: gemini (model: {GEMINI_MODEL})\n")
else:
    print(f"Using LLM provider: {LLM_PROVIDER}\n")

question = (
    "What is the current stock price of Tesla (TSLA)? "
    "Also find the latest news about Tesla."
)

response = agent_executor.invoke({"input": question})

print_react_trace(
    question,
    response.get("intermediate_steps", []),
    response["output"],
)

print(response["output"])
