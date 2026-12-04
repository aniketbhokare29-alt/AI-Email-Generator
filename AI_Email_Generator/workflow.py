"""Build and invoke the sequential LangGraph email-generation workflow."""

from langgraph.graph import END, START, StateGraph

from nodes import generate_email, improve_email, understand_requirement
from state import EmailGeneratorState


def build_email_workflow():
    """Create and compile the three-node email workflow.

    A LangGraph ``StateGraph`` passes the shared state through each node. Each
    node returns its own state update, and the edges define the execution order.
    """
    graph = StateGraph(EmailGeneratorState)

    graph.add_node("understand_requirement", understand_requirement)
    graph.add_node("generate_email", generate_email)
    graph.add_node("improve_email", improve_email)

    # The fixed edges make this a simple sequential workflow:
    # START -> understand -> generate -> improve -> END.
    graph.add_edge(START, "understand_requirement")
    graph.add_edge("understand_requirement", "generate_email")
    graph.add_edge("generate_email", "improve_email")
    graph.add_edge("improve_email", END)

    return graph.compile()


# Compile once when the module is imported; invoke() runs it for each request.
email_workflow = build_email_workflow()


def run_email_workflow(user_input: str) -> EmailGeneratorState:
    """Run the compiled workflow and return its complete final state."""
    if not user_input or not user_input.strip():
        raise ValueError("Please enter your email requirements before continuing.")

    initial_state: EmailGeneratorState = {"user_input": user_input.strip()}
    return email_workflow.invoke(initial_state)
