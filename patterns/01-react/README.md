# ReAct Pattern — Stock Research Agent

> **Agentic AI Design Patterns | Pattern 01**

A LangChain **ReAct agent** that combines live web search (Tavily) with a custom stock price tool (yfinance) to answer research questions about stocks and companies.

---

## What is the ReAct Pattern?

**ReAct** = **Re**asoning + **Act**ing.

The AI **thinks**, then **uses a tool**, then **reads the result** — and repeats until done.

### The 4 steps (in simple terms)

| Step | What happens | Example |
|------|----------------|---------|
| **1. Thought** | LLM thinks step-by-step about what to do next | *"I need Tesla's stock price first"* |
| **2. Action** | LLM picks a tool and calls it | `get_stock_price("TSLA")` |
| **3. Observation** | Your code runs the tool and returns the real result | *"TSLA = $248.50"* |
| **4. Iteration** | LLM thinks again using that result; loop continues | *"Now I need news"* → search tool → ... |

```
Thought  →  Action  →  Observation
   ↑                        |
   └──── Iteration ─────────┘
```

**Why it matters:** The LLM does not guess live data from memory. It uses **real tools** and can **retry** if something fails.

**ReAct vs Chain-of-Thought:** CoT only thinks inside the model. ReAct thinks **and** acts on the real world.

---

## Why these libraries?

| Piece | Why we use it |
|-------|----------------|
| **LangChain** | `create_react_agent` + `AgentExecutor` implement the ReAct loop so you do not write parse/retry logic yourself |
| **LangChain Hub** (`hwchase17/react`) | Standard ReAct prompt — Thought / Action / Observation format the model follows |
| **Tavily** | Web search tuned for LLM agents; returns readable snippets for news and facts |
| **yfinance** | Free live stock quotes via Yahoo Finance — no market-data API key or paid plan |
| **python-dotenv** | Loads API keys from `.env` so secrets stay out of your code |
| **Streamlit** (`app.py` only) | Simple browser UI to ask questions and see the trace without reading terminal logs |

**Why two tools?** Stock price and news need different sources. One tool for prices (`get_stock_price`), one for search (`tavily_search`). The agent picks which to call and in what order.

**Why `temperature=0`?** More consistent tool choices when learning the pattern (less random creativity).

---

## Demo

**Query:** *"What is Tesla's current stock price and latest news?"*

```
Thought: I need Tesla's stock price first.
Action: get_stock_price | Input: TSLA
Observation: Tesla, Inc. | Price: $248.50 | Change: +1.23%

Thought: Now I'll search for the latest news.
Action: tavily_search | Input: Tesla latest news
Observation: Tesla announces new Gigafactory in India...

Thought: I have both. I can answer now.
Final Answer: Tesla (TSLA) is at $248.50 (+1.23%). Latest news: ...
```

---

## Project Structure

```
patterns/01-react/
├── main.py           # CLI — read this first (① Tools → ② LLM → ③ Agent → ④ Run)
├── app.py            # Streamlit — same four steps, then UI
├── utils.py          # API keys + get_llm() — skim later
├── app_ui.py         # Streamlit styling only — skip when learning ReAct
├── requirements.txt
├── .env.example      # copy to .env and add your keys
├── assets/
│   ├── streamlit-ui.png
│   └── streamlit-trace.png
└── README.md
```

### What to read first

Open **`main.py`** and read only the four numbered blocks (~70 lines). That is the whole ReAct pattern. Ignore `utils.py` and `app_ui.py` until you want to change providers or the page look.

---

## API Keys Needed

| Key | When needed | Get it from | Free tier |
|-----|-------------|-------------|-----------|
| `OPENAI_API_KEY` | LLM = OpenAI (default) | https://platform.openai.com/api-keys | $5 free credit on signup |
| `GOOGLE_API_KEY` | LLM = Gemini | https://aistudio.google.com/app/apikey | Free tier available |
| `TAVILY_API_KEY` | Web search tool | https://app.tavily.com | 1,000 searches/month free |

> `yfinance` (stock prices) requires **no API key**.  
> **Ollama** requires **no API key** — runs locally after installing [ollama.ai](https://ollama.ai).

### Switch LLM provider

**CLI (`main.py`)** — in `.env`:

```env
LLM_PROVIDER=gemini
GOOGLE_API_KEY=your-key-from-aistudio.google.com
GEMINI_MODEL=gemini-2.5-flash-lite
```

Options: `openai` | `gemini` | `ollama`  
Gemini models: `gemini-2.5-flash-lite` (default, better free limits), `gemini-2.5-flash`, `gemini-2.0-flash`, etc.

### Free tier tips (avoid 429 errors)

| Option | Cost | Notes |
|--------|------|--------|
| **Ollama** | Free, unlimited locally | `LLM_PROVIDER=ollama` + [ollama.ai](https://ollama.ai) + `ollama pull llama3.2` |
| **Gemini Flash Lite** | Free API | `GEMINI_MODEL=gemini-2.5-flash-lite` — higher RPM than `gemini-2.5-flash` (5/min) |
| **Wait ~1 min** | Free | After 429, wait for the retry time in the error message |
| **Tavily** | 1000 searches/mo free | Still needed for web search |

One ReAct query = **3–5 LLM calls**, so on free Gemini you can only run ~1–2 agent queries per minute.

**Streamlit (`app.py`)** — use the **LLM Provider** dropdown in the sidebar (no `.env` change needed).

For Gemini, also install:
```bash
pip install langchain-google-genai
```

---

## Setup

### macOS

```bash
git clone https://github.com/eshant-sah-501/agentic-ai-design-pattern.git
cd agentic-ai-design-pattern/patterns/01-react
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install langchain-classic langchainhub
cp .env.example .env
open .env
```

### Windows

```bash
git clone https://github.com/eshant-sah-501/agentic-ai-design-pattern.git
cd agentic-ai-design-pattern/patterns/01-react
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install langchain-classic langchainhub
copy .env.example .env
notepad .env
```

### Linux

```bash
git clone https://github.com/eshant-sah-501/agentic-ai-design-pattern.git
cd agentic-ai-design-pattern/patterns/01-react
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install langchain-classic langchainhub
cp .env.example .env
nano .env
```

---

## Run

### CLI (terminal)

```bash
python main.py
```

### Streamlit app (browser UI)

```bash
streamlit run app.py
```

Opens **http://localhost:8501** with a live ReAct trace and final answer.


### Streamlit UI

![Stock Research Agent — ask a question and run the agent](./assets/streamlit-ui.png)

### Live ReAct trace

After you click **Run Agent**, you see each loop: Question → Thought → Action → Observation → Final Answer.

![ReAct cycle — live trace for a GOOGL query](./assets/streamlit-trace.png)

---

## Example Queries to Try

- `What is the current stock price of Apple and its latest news?`
- `What is Google's stock price today?`
- `Find the latest news about Microsoft`
- `What is the stock ticker for Amazon and what is its price?`

---

## How the code maps to ReAct

| Code | Role |
|------|------|
| `TavilySearch` | Tool — search the web for news |
| `get_stock_price` | Tool — live price via yfinance |
| `hub.pull("hwchase17/react")` | Prompt — ReAct format for the LLM |
| `create_react_agent(...)` | Connects LLM + tools + prompt |
| `AgentExecutor(...)` | Runs the Thought → Action → Observation loop |
| `agent_executor.invoke({"input": "..."})` | Your question in, final answer out |

---

## Part of the Agentic AI Design Patterns Series

More patterns will be added to [agentic-ai-design-pattern](https://github.com/eshant-sah-501/agentic-ai-design-pattern). Pattern 01 (ReAct) is available now.
