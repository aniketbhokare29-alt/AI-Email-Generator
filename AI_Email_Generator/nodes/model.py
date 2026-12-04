"""Shared Gemini client setup used by the workflow nodes."""

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def get_chat_model() -> ChatGoogleGenerativeAI:
    """Create a Gemini chat model, loading local settings from this project."""
    load_dotenv(dotenv_path=PROJECT_ROOT / ".env")

    # GOOGLE_API_KEY is the standard LangChain setting; GEMINI_API_KEY is also
    # accepted as an intuitive alternative for users following Google's naming.
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "Gemini API key is missing. Copy .env.example to .env and set "
            "GOOGLE_API_KEY, or export GOOGLE_API_KEY in your environment."
        )

    model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
    return ChatGoogleGenerativeAI(
        model=model_name,
        api_key=api_key,
        temperature=0.4,
    )


def invoke_gemini(system_prompt: str, user_prompt: str) -> str:
    """Call Gemini and return only its text, with a useful API error message."""
    model = get_chat_model()
    try:
        response = model.invoke(
            [("system", system_prompt), ("human", user_prompt)]
        )
    except Exception as exc:
        raise RuntimeError(
            "Gemini could not complete the request. Check your API key, model "
            "name, network connection, and API quota. "
            f"Details: {exc}"
        ) from exc

    content: Any = response.content
    if isinstance(content, str):
        text = content.strip()
    elif isinstance(content, list):
        # Newer chat integrations may represent message content as text blocks.
        text = "\n".join(
            str(block.get("text", ""))
            for block in content
            if isinstance(block, dict) and block.get("text")
        ).strip()
    else:
        text = str(content).strip()

    if not text:
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return text
