"""LangGraph node that polishes the generated email."""

from .model import invoke_gemini
from state import EmailGeneratorState


def improve_email(state: EmailGeneratorState) -> dict[str, str]:
    """Correct grammar and improve readability without changing meaning."""
    draft_email = str(state.get("draft_email", "")).strip()
    if not draft_email:
        raise ValueError("The email draft is missing. Run generate_email first.")

    system_prompt = """You are a careful email editor. Correct spelling and grammar,
improve sentence structure and readability, and keep the email professional and
clear. Preserve the original meaning, details, subject, greeting, and closing.
Do not add facts or personal information. Return only the revised email."""

    final_email = invoke_gemini(
        system_prompt,
        f"Polish this draft without changing its meaning.\n\n"
        f"<draft_email>\n{draft_email}\n</draft_email>",
    )
    return {"final_email": final_email}
