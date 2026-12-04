"""LangGraph node that drafts a complete email from analyzed requirements."""

from .model import invoke_gemini
from state import EmailGeneratorState


def generate_email(state: EmailGeneratorState) -> dict[str, str]:
    """Create a professional email while preserving the original intention."""
    requirements = str(state.get("requirements", "")).strip()
    if not requirements:
        raise ValueError(
            "Email requirements are missing. Run understand_requirement first."
        )

    system_prompt = """You write clear, professional emails based only on supplied
requirements. Include a useful Subject line, greeting, body, and closing. Keep
the user's purpose and tone. Do not fabricate personal details or specific facts.
If a detail is missing, phrase the email naturally without it or use a neutral
placeholder such as [Recipient Name] only when needed. Return only the email."""

    draft_email = invoke_gemini(
        system_prompt,
        f"Write an email using these analyzed requirements.\n\n"
        f"<requirements>\n{requirements}\n</requirements>",
    )
    return {"draft_email": draft_email}
