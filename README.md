# AI Email Generator

AI Email Generator is a beginner-friendly web app that turns a short description
into a polished email. The Streamlit interface sends the request through a
three-step LangGraph workflow: understand the requirements, draft the email,
then improve the draft's grammar and readability.

## Features

- Generates emails from a topic or short set of notes.
- Separately analyzes requirements, drafts the email, and polishes the draft.
- Produces an email with a subject, greeting, body, and closing.
- Instructs the model not to invent missing personal details.
- Includes example prompts, a loading indicator, and input and API error handling.
- Lets you copy the final email from its code block or download it as a text file.
- Keeps the Gemini API key in a local `.env` file.

## Technology stack

- Python 3.11 or newer
- Streamlit for the web interface
- LangGraph for workflow state and orchestration
- LangChain with `langchain-google-genai` for Gemini
- Google Gemini API, using `gemini-3.5-flash-lite` by default
- `python-dotenv` for loading local environment variables

The package version ranges are in `requirements.txt`. The default Gemini model
is configurable using `GEMINI_MODEL` in `.env`.

## Workflow architecture

```mermaid
flowchart LR
    START --> Understand[Understand Requirement]
    Understand --> Generate[Generate Email]
    Generate --> Improve[Improve Email]
    Improve --> END
```

1. **Understand Requirement** identifies the purpose, recipient, tone, and
   details supplied by the user. Missing information is marked as not specified.
2. **Generate Email** creates a complete first draft from that summary.
3. **Improve Email** fixes grammar and improves readability while preserving
   the draft's original meaning.

Each step is a separate Python node. `workflow.py` connects and compiles them;
`app.py` calls the compiled workflow when the user selects **Generate email**.

## Project structure

```text
AI_Email_Generator/
├── app.py                 # Streamlit interface
├── workflow.py            # LangGraph construction and invocation
├── state.py               # Shared TypedDict state
├── requirements.txt       # Python dependencies
├── .env.example           # Safe environment-variable template
├── .gitignore             # Excludes secrets and local Python files
├── README.md
└── nodes/
    ├── __init__.py
    ├── model.py           # Shared Gemini setup and invocation helper
    ├── understand.py      # Requirement analysis node
    ├── generate.py        # Email drafting node
    └── improve.py          # Email editing node
```

## Installation

Open a terminal in the repository, then move into the project directory:

```powershell
cd AI_Email_Generator
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell prevents activation, you can run the virtual environment's Python
directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On macOS or Linux, use:

```bash
cd AI_Email_Generator
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configure the Gemini API

1. Create or select a Gemini API key in [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Copy the example file to a local `.env` file:

   ```powershell
   Copy-Item .env.example .env
   ```

   On macOS or Linux, use `cp .env.example .env`.

3. Open `.env` and replace the placeholder value:

   ```dotenv
   GOOGLE_API_KEY=put_your_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```

The model setting is optional; if omitted, the app uses
`gemini-3.5-flash-lite`. The LangChain Gemini integration also accepts
`GEMINI_API_KEY`, but this project template uses the standard `GOOGLE_API_KEY`
name. Keep `.env` private; `.gitignore` excludes it from Git.

If the key is missing, the app displays a message telling you to create `.env`
from `.env.example` and add `GOOGLE_API_KEY`.

## Run the app

From the `AI_Email_Generator` directory, with the virtual environment active:

```powershell
streamlit run app.py
```

Streamlit prints a local address in the terminal and normally opens the app in
your browser. Enter an email request or select an example in the sidebar, then
choose **Generate email**. The finished email appears below the input. Use the
copy icon in the email block or choose **Download email**.

## Example requests

- Write an email requesting two days of leave from my manager.
- Write an email to my professor requesting an assignment deadline extension.
- Write an email applying for a software development internship.
- Write a follow-up email after a job interview.

### Example output format

For the request “Write an email requesting two days of leave from my manager,”
the app may produce an email in this format. The exact wording will vary:

```text
Subject: Request for Two Days of Leave

Dear [Manager's Name],

I hope you're doing well. I am writing to request two days of leave. Please let
me know if you need any additional information or if I should arrange coverage
for my responsibilities during that time.

Thank you for your consideration.

Best regards,
[Your Name]
```

The request did not supply a manager's name or leave dates, so the example keeps
those details generic instead of making them up.

## How the LangGraph pieces fit together

### State

`EmailGeneratorState` in `state.py` is a `TypedDict` describing the information
that travels through the workflow:

- `user_input`: the user's original request; required to start the graph.
- `requirements`: the structured analysis created by the first node.
- `draft_email`: the email created by the second node.
- `final_email`: the improved email created by the final node.

The node-produced fields are optional at the beginning because they are added
one at a time as the graph runs.

### Nodes

Nodes are Python functions that receive the current state and return updates to
it. For example, `understand_requirement()` reads `user_input` and returns a
`requirements` value. The other nodes follow the same pattern for
`draft_email` and `final_email`.

### Edges

Edges define which node runs next. This project uses fixed edges to keep the
workflow easy to follow:

```text
START -> understand_requirement -> generate_email -> improve_email -> END
```

### START and END

`START` is the special graph entry point. The first edge sends execution from
`START` to `understand_requirement`. `END` is the special exit point, reached
after `improve_email` has returned the final email.

### compile()

`StateGraph` is the builder used to add state, nodes, and edges. Calling
`compile()` checks the graph structure and turns the builder into a runnable
workflow. This app compiles the graph once when `workflow.py` is imported.

### invoke()

`invoke()` runs the compiled workflow synchronously. `run_email_workflow()` in
`workflow.py` validates the user's text, starts the graph with
`{"user_input": ...}`, and returns the final state after all three nodes have
run.

## Troubleshooting

- **Missing API key:** Make sure `.env` exists beside `app.py` and contains a
  valid `GOOGLE_API_KEY`.
- **Model or API error:** Check that the configured model is available to your
  Gemini API key, and that your account has API access and quota.
- **Dependency/import error:** Activate the project's virtual environment and
  run `pip install -r requirements.txt` again.
- **Empty request:** Enter a description or use one of the example prompts.

## Useful references

- [LangGraph documentation](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangChain Gemini integration](https://reference.langchain.com/python/langchain-google-genai/chat_models/ChatGoogleGenerativeAI)
- [Google Gemini models](https://ai.google.dev/gemini-api/docs/models)
- [Streamlit documentation](https://docs.streamlit.io/)
