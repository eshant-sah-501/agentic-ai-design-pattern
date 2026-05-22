"""Env keys, LLM factory, and CLI trace printing — skim after main.py."""

import os

from dotenv import load_dotenv

load_dotenv()


def _clean_env(value: str | None) -> str | None:
    if not value:
        return None
    return value.strip().strip('"').strip("'")


OPENAI_API_KEY = _clean_env(os.getenv("OPENAI_API_KEY"))
TAVILY_API_KEY = _clean_env(os.getenv("TAVILY_API_KEY"))
GOOGLE_API_KEY = _clean_env(os.getenv("GOOGLE_API_KEY"))

_GEMINI_ALIASES = {
    "gemini 2.5 pro": "gemini-2.5-pro",
    "gemini 2.5 flash": "gemini-2.5-flash",
    "gemini 2.5 flash lite": "gemini-2.5-flash-lite",
    "gemini 2 flash": "gemini-2.0-flash",
    "gemini 2 flash lite": "gemini-2.0-flash-lite",
}


def normalize_gemini_model(name: str | None) -> str:
    default = "gemini-2.5-flash-lite"
    if not name:
        return default
    raw = name.strip()
    key = raw.lower().replace("₹", "").replace("$", "").strip()
    if key in _GEMINI_ALIASES:
        return _GEMINI_ALIASES[key]
    if raw.startswith("gemini-") and " " not in raw:
        return raw
    return default


GEMINI_MODEL = normalize_gemini_model(_clean_env(os.getenv("GEMINI_MODEL")))
LLM_PROVIDER = (_clean_env(os.getenv("LLM_PROVIDER")) or "openai").lower()
PROVIDER_INDEX = {"openai": 0, "gemini": 1, "ollama": 2}


def get_llm(provider: str | None = None):
    """provider: None = use .env LLM_PROVIDER; or 'openai'|'gemini'|'ollama' / sidebar labels."""
    if provider in ("OpenAI", "Gemini", "Ollama"):
        p = provider.lower()
    elif provider:
        p = provider.lower()
    else:
        p = LLM_PROVIDER

    if p == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            temperature=0,
            google_api_key=GOOGLE_API_KEY,
        )
    if p == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(model="llama3.2", temperature=0)

    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        model="gpt-3.5-turbo",
        temperature=0,
        api_key=OPENAI_API_KEY,
    )


def require_key(name: str, value: str | None) -> None:
    if not value or value.strip().lower().startswith("your-"):
        raise SystemExit(
            f"{name} is missing or still a placeholder in .env.\n"
            "Copy .env.example → .env and paste your real key."
        )


def validate_cli_env() -> None:
    if LLM_PROVIDER not in ("openai", "gemini", "ollama"):
        raise SystemExit(f"Unknown LLM_PROVIDER={LLM_PROVIDER!r}")
    if LLM_PROVIDER == "openai":
        require_key("OPENAI_API_KEY", OPENAI_API_KEY)
    elif LLM_PROVIDER == "gemini":
        require_key("GOOGLE_API_KEY", GOOGLE_API_KEY)
    require_key("TAVILY_API_KEY", TAVILY_API_KEY)


def print_react_trace(question: str, intermediate_steps, output: str) -> None:
    print("\n--- Agent trace ---")
    print(f"\n[Question] {question}")
    for i, (action, observation) in enumerate(intermediate_steps, 1):
        print(f"\n--- ReAct loop {i} ---")
        if action.log:
            print(f"[Thought] {action.log}")
        print(f"[Action] {action.tool}({action.tool_input})")
        obs = str(observation)
        if len(obs) > 400:
            obs = obs[:400] + "..."
        print(f"[Observation] {obs}")
    print("\n[Final Answer]")
    print(output)
    print("--- end trace ---\n")
