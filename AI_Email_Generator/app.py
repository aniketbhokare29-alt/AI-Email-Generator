"""Streamlit frontend for the AI Email Generator."""

import streamlit as st

from workflow import run_email_workflow


EXAMPLE_PROMPTS = {
    "Leave request": "Write an email requesting two days of leave from my manager.",
    "Assignment extension": (
        "Write an email to my professor requesting an assignment deadline extension."
    ),
    "Internship application": (
        "Write an email applying for a software development internship."
    ),
    "Interview follow-up": "Write a follow-up email after a job interview.",
}


st.set_page_config(
    page_title="AI Email Generator",
    page_icon="✉️",
    layout="centered",
)

st.markdown(
    """
    <style>
        .block-container {max-width: 920px; padding-top: 2.5rem; padding-bottom: 3rem;}
        .hero-caption {font-size: 1.08rem; color: #64748b; margin-top: -0.5rem;}
        div.stButton > button[kind="primary"] {border-radius: 10px; min-height: 2.8rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("✉️ AI Email Generator")
st.markdown(
    '<p class="hero-caption">Turn a few notes into a clear, professional email. '
    "Your request is analyzed, drafted, and polished in a three-step AI workflow.</p>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.subheader("Try an example")
    selected_example = st.selectbox(
        "Choose a prompt",
        options=list(EXAMPLE_PROMPTS),
        index=None,
        placeholder="Select an example...",
    )
    if st.button("Use example", use_container_width=True):
        if selected_example:
            st.session_state["requirements_input"] = EXAMPLE_PROMPTS[selected_example]
    st.caption("You can edit an example or write your own request.")

st.subheader("What should the email say?")
requirements_input = st.text_area(
    "Describe the purpose, recipient, tone, and any details to include.",
    key="requirements_input",
    height=180,
    placeholder=(
        "For example: Ask my manager for two days of leave next Thursday and Friday. "
        "Keep the tone polite and mention that I will hand off urgent work."
    ),
    label_visibility="visible",
)

generate_clicked = st.button(
    "Generate email",
    type="primary",
    use_container_width=True,
)

if generate_clicked:
    cleaned_input = requirements_input.strip()
    if not cleaned_input:
        st.error("Please describe the email you need before generating it.")
    else:
        # Clear any previous result so a failed request cannot leave stale output.
        st.session_state.pop("generated_email", None)
        st.session_state.pop("generated_for", None)
        try:
            with st.spinner(
                "Understanding your request, drafting the email, and polishing it..."
            ):
                result = run_email_workflow(cleaned_input)
            final_email = result.get("final_email", "").strip()
            if not final_email:
                st.error("The workflow finished without returning a final email. Please try again.")
            else:
                st.session_state["generated_email"] = final_email
                st.session_state["generated_for"] = cleaned_input
        except ValueError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"The email could not be generated. {exc}")

current_input = st.session_state.get("requirements_input", "").strip()
final_email = st.session_state.get("generated_email", "")
generated_for = st.session_state.get("generated_for", "")

if final_email and current_input == generated_for:
    st.divider()
    st.subheader("Your email is ready")
    st.caption("Use the copy icon in the email block, or download the text file.")

    # Streamlit's code block includes a built-in copy-to-clipboard control.
    st.code(final_email, language=None, wrap_lines=True)
    st.download_button(
        label="Download email",
        data=final_email,
        file_name="generated_email.txt",
        mime="text/plain",
        use_container_width=True,
    )

st.divider()
st.caption("Built with Streamlit, LangGraph, LangChain, and Google Gemini.")
