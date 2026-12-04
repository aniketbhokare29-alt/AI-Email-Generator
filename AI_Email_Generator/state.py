"""Shared state carried between LangGraph workflow nodes."""

from typing import Required, TypedDict


class EmailGeneratorState(TypedDict, total=False):
    """Values passed into and produced by the sequential email workflow.

    Only ``user_input`` is needed to start the graph. Each node fills in its
    corresponding output as the workflow progresses, so the other fields are
    optional at invocation time.
    """

    # The request entered by the user in the Streamlit app.
    user_input: Required[str]

    # A structured summary of the purpose, recipient, tone, and key details.
    requirements: str

    # The first complete email produced from the summarized requirements.
    draft_email: str

    # The final email after grammar, clarity, and tone improvements.
    final_email: str
