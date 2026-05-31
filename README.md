# FinBuddy

FinBuddy is an AI-powered personal finance application designed specifically for Generation Z users. I have created a Streamlit application from my Figma mock up to show the proof of concept of using AI in my chatbot and bills classifier. The AI runs entirely on your own machine through [Ollama](https://ollama.com), so your financial data never leaves your computer. The app is built as a Streamlit multipage application with a strict separation between data, presentation, and AI logic.

## Getting Started

1. Install [Ollama](https://ollama.com/download). For MacOS the command is `curl -fsSL https://ollama.com/install.sh | sh`

2. After installing Ollama, install the models FinBuddy uses. The default chat model is `llama3.1:8b` and the bills classifier uses the vision model `llama3.2-vision:11b`:

   ```bash
   ollama pull llama3.1:8b
   ollama pull llama3.2-vision:11b
   ```

3. Start the Ollama server (leave it running in its own terminal):

   ```bash
   ollama serve
   ```

4. Create a virtual environment and install the Python dependencies:

   ```bash
   uv venv --python 3.13
   source .venv/bin/activate
   uv pip install -r requirements.txt
   ```

5. Run the app
   ```bash
   streamlit run app.py
   ```

   Streamlit will open FinBuddy in your browser. If Ollama is not running, the chat assistant degrades gracefully with an offline message instead of crashing, so the rest of the app still works.

## Features

- **Fin, the chatbot.** A conversational assistant docked on every page. Fin shares one conversation as you navigate, and either you or Fin can start it (mixed-initiative). Replies can be rated Helpful, Not Helpful, or Inaccurate.
- **Grounded answers.** Every request is prefixed with a system prompt that embeds your real numbers (health score, weekly budget, retirement progress, recent transactions, spending by category), so Fin uses the same figures shown on screen and is instructed not to invent values.
- **Explainable AI (XAI).** Each reply includes a "How I got this" expander listing the reasoning steps, so you can see why Fin said what it said rather than trusting a black box.
- **Bills classifier.** Upload a PDF or Excel/CSV export, or a photo of a receipt or statement, and the AI extracts each transaction and classifies it into one of eight budget categories. Manual entry is also supported.
- **Human-in-the-loop review.** Nothing is saved until you review it. Extracted rows land in a review table where you confirm or fix the category before saving.
- **Dashboard.** Financial health score, weekly budget progress, savings and retirement goals, spending by category, AI insights, and a Tip of the Week.
- **Reports.** Spending donut by category, monthly trend, a weekly recap, and a retirement projection that is deliberately rule-based (a deterministic compound-interest formula), not AI.
- **Goals.** Savings-goal cards with progress and an add-a-goal dialog.
- **Learn.** Bite-size, beginner-friendly financial-literacy lessons (HYSA, credit, BNPL, 401k) with length and difficulty shown.
- **Settings.** Profile, preferences including Fin's tone, weekly budget limit, and privacy controls to export or delete your data.

## How the AI Works

Fin is the one component that performs live AI inference, implemented in `finbuddy/chat.py` and `finbuddy/llm.py`.

- **Model.** A local LLM served by Ollama. The default is `llama3.1:8b`, configurable via the `OLLAMA_CHAT_MODEL` environment variable. The bills classifier uses `llama3.2-vision:11b`, configurable via `OLLAMA_VISION_MODEL`.
- **Structured output.** Calls use Ollama's JSON mode and ask the model to return an object shaped `{"steps": [...], "answer": "..."}`. The answer is the user-facing reply; the steps power the explainability expander.


### What is not live AI

To set correct expectations, some on-screen items labelled with a robot icon are pre-written demo content stored in `finbuddy/data.json`, not generated at runtime: the Dashboard "AI Insights", the Reports weekly summary, and the Goals advice. The retirement projection is a rule-based formula, not AI. Keeping the demo content and the chatbot's grounding derived from the same single data source means the figures on screen and Fin's answers always agree.

### Architecture

The codebase is split by responsibility, with clear one-way dependencies:

| Module | Responsibility |
|--------|----------------|
| `app.py` | Entry point and Dashboard. Composes the top bar, dashboard cards, and Fin's chat column. |
| `pages/` | One thin script per screen (Transactions, Goals, Reports, Learn, Settings). |
| `finbuddy/data.py` (+ `data.json`) | The single source of truth. All numbers, copy, lessons, categories, and the chatbot's grounding live here. |
| `finbuddy/ui.py` | Presentation layer: CSS theme, reusable card builders, sidebar/navigation, and page scaffolding. |
| `finbuddy/chat.py` | The Fin chat panel: rendering messages, feedback, and the explainability steps. |
| `finbuddy/llm.py` | AI layer: talking to Ollama, building the grounding prompt, and classifying uploaded documents. |

The data layer does not know the UI or AI exist; the AI layer depends only on data; the UI depends on both, and neither depends back on it.

## Tech Stack

- Python 3.13
- Streamlit (multipage app) for the UI
- Ollama running a local LLM for the assistant and bills classifier
- pydantic for validating extracted transactions
- pypdf and openpyxl for reading PDF and Excel uploads
- Custom CSS injected into Streamlit for a branded look

## Limitations and Future Work

- The dashboard and reports figures, and the "AI Insights" text, are demo data, not a real account integration.
- Chat history is kept within a host session and is lost on refresh.
- There is always a risk of AI hallucination, which is exactly why human-in-the-loop review exists.
- Fin's quality depends on the chosen local model; a larger Ollama model improves answers at the cost of speed.

Planned next steps include linking real bank accounts for automatic import, user accounts so data and chat persist, upgrading Fin into a RAG agent, and a native mobile version.

## Disclaimer

FinBuddy's AI features are for budgeting and financial literacy only. They are not financial advice and are not a replacement for a professional financial advisor.
