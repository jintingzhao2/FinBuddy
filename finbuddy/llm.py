import io
import json
import os

from pydantic import BaseModel

from . import data

try:
    import ollama
except ImportError:
    ollama = None

CHAT_MODEL = os.environ.get("OLLAMA_CHAT_MODEL", "llama3.1:8b")
VISION_MODEL = os.environ.get("OLLAMA_VISION_MODEL", "llama3.2-vision:11b")

SUGGESTED_QUESTIONS = [
    "How do I save more?",
    "Am I on track?",
    "What is APR?",
]

LEARN_QUESTIONS = [
    "What is an emergency fund?",
    "Should I pay debt or save first?",
    "How do credit cards work?",
]

SEED_CHAT = [
    {
        "role": "assistant",
        "content": "Hey Jin Ting! 👋 I noticed your retirement is at 8% of your $1M goal. "
        "You're doing well — just a heads up to stay mindful of spending this week!",
    },
    {
        "role": "user",
        "content": "What did I spend the most on?",
    },
    {
        "role": "assistant",
        "content": "Your top category is **Housing & Utilities** at $320 (38%). "
        "Food & Groceries came second at $280. Want tips to trim either one?",
    },
]

GOAL_ADVICE = (
    "Based on your current savings rate, you'll reach your <b>Vacation Fund</b> in about "
    "4 months — right on time! For the <b>New Laptop</b>, try saving an extra $50/week to "
    "stay on track. And for <b>Retirement</b>, at $2,000/month you're projected to pass "
    "$4.5M by age 60. You're doing great — keep it up! 🎯"
)

REPORT_SUMMARY = (
    "You spent <b>$840</b> this period — <b>$112 more</b> than last time, mostly from "
    "<b>3 extra restaurant visits</b>. Your biggest category is <b>Housing &amp; "
    "Utilities</b> at $320 (38%), with <b>Food</b> close behind at $280. You still have "
    "<b>$160</b> of budget left, so you're on track. Trimming dining out is the easiest "
    "win this week."
)

_OFFLINE = {
    "answer": "I'm offline right now — install & start Ollama to chat live "
    "(`pip install -r requirements.txt`).",
    "steps": [],
}
_UNREACHABLE = {
    "answer": "I can't reach my brain (Ollama) right now. Start it with "
    "`ollama serve`, then ask me again! 🙂",
    "steps": [],
}


_PROMPT_TEMPLATE = """\
You are "Fin", a friendly personal-finance and budgeting buddy for {user_name},
a {user_age}-year-old in {user_city}. Be warm, concise, and specific — cite
the real numbers below. You help with budgeting and financial literacy only; for
personalized investment, tax, or legal advice, gently recommend a professional.

# SNAPSHOT
{snapshot}

# SPENDING THIS MONTH BY CATEGORY
{spending}

# RECENT TRANSACTIONS
{transactions}

# HOW TO RESPOND
- Keep it short and human (2-4 sentences unless asked for depth).
- Use the numbers above; don't invent figures.
- Encourage good habits without being preachy.

# OUTPUT FORMAT (IMPORTANT)
Reply with ONLY a JSON object — no prose, no markdown fences — shaped exactly:
{{
  "steps": ["<step 1>", "<step 2>", "..."],
  "answer": "<the reply the user sees>"
}}
- "steps": a numbered chain of HOW you reasoned to the answer — 2 to 5 short,
  plain sentences, in order. Describe your thinking (what you looked at, what
  you compared, what you concluded). Do NOT just restate the answer, and do NOT
  dump raw numbers as a list — explain the move you made at each step.
- "answer": your normal warm, concise reply, in the same voice as always.
"""


def _snapshot() -> str:
    h, b, r, v = data.HEALTH, data.WEEKLY_BUDGET, data.RETIREMENT, data.VACATION_GOAL
    budget_pct = round(b["spent"] / b["limit"] * 100)
    return (
        f"- Financial health score: {h['score']}/100 ({h['label']})\n"
        f"- Weekly budget: ${b['spent']} spent of ${b['limit']}\n"
        f"  ({budget_pct}% — {b['note']})\n"
        f"- Retirement: {r['progress_pct']}% toward {r['target']};\n"
        f"  contributing ${r['monthly']}/mo, targeting retirement at {r['retire_age']}\n"
        f"- Vacation goal: ${v['saved']} saved of ${v['target']}"
    )


def _spending_lines() -> str:
    return "\n".join(f"  * {category}: ${amount}" for category, amount in data.SPENDING)


def _transaction_lines() -> str:
    return "\n".join(
        f"  * {name} ({sublabel}) on {date}: ${amount:+,.2f}"
        for name, sublabel, date, amount, _, _ in data.TRANSACTIONS
    )


def build_profile() -> str:
    return _PROMPT_TEMPLATE.format(
        user_name=data.USER["name"],
        user_age=data.USER["age"],
        user_city=data.USER["city"],
        snapshot=_snapshot(),
        spending=_spending_lines(),
        transactions=_transaction_lines(),
    )


def _parse_reply(raw: str) -> dict:
    payload = json.loads(raw)
    answer = str(payload.get("answer", "")).strip()
    steps = [str(step).strip() for step in payload.get("steps", []) if str(step).strip()]
    return {"answer": answer or raw.strip(), "steps": steps}


def ask(history: list) -> dict:
    if ollama is None:
        return _OFFLINE
    try:
        resp = ollama.chat(
            model=CHAT_MODEL,
            messages=[{"role": "system", "content": build_profile()}, *history],
            format="json",
        )
        return _parse_reply(resp.message.content)
    except Exception:
        return _UNREACHABLE


# --- Document classification ----------------------------------------------
# Reads an uploaded statement/receipt, extracts each transaction, and tags it
# with one of data.CATEGORY_OPTIONS. Text files (PDF/CSV/Excel) are parsed
# locally then sent to CHAT_MODEL; photos go straight to the vision model.

_IMAGE_TYPES = {"png", "jpg", "jpeg", "webp"}
_MAX_DOC_CHARS = 12000


class _ExtractedTxn(BaseModel):
    date: str
    description: str
    amount: float
    category: str


class _ExtractedTxns(BaseModel):
    transactions: list[_ExtractedTxn]


_EXTRACT_PROMPT = """\
You are a bank-statement parser for a personal budgeting app. Extract EVERY
transaction from the {source} and classify each one.

# CATEGORIES (pick the single best fit for each transaction)
{categories}

# RULES
- amount: a plain number. Use a NEGATIVE value for money leaving the account
  (purchases, withdrawals, fees, bills) and a POSITIVE value for money coming in
  (deposits, paychecks, refunds). No currency symbols or commas.
- date: keep it short, like "May 9" or "05/09/2025" — use what the source shows.
- description: the merchant or store name, cleaned up
  (e.g. "WHOLEFDS MKT #123" -> "Whole Foods Market").
- category: EXACTLY one label from the CATEGORIES list above. If you genuinely
  cannot tell, use an empty string "".
- Skip headers, running balances, subtotals, and totals — real transactions only.

Reply with ONLY a JSON object shaped exactly:
{{"transactions": [{{"date": "...", "description": "...", "amount": -0.00, "category": "..."}}]}}
"""


def _category_list() -> str:
    return "\n".join(f"- {category}" for category in data.CATEGORY_OPTIONS)


def _text_from_pdf(blob: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(blob))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def _text_from_excel(blob: bytes) -> str:
    from openpyxl import load_workbook

    workbook = load_workbook(io.BytesIO(blob), read_only=True, data_only=True)
    lines = []
    for sheet in workbook.worksheets:
        for row in sheet.iter_rows(values_only=True):
            cells = [str(cell) for cell in row if cell is not None]
            if cells:
                lines.append(" | ".join(cells))
    return "\n".join(lines)


def _text_from_csv(blob: bytes) -> str:
    return blob.decode("utf-8", errors="replace")


_TEXT_EXTRACTORS = {
    "pdf": ("PDF bank statement below", _text_from_pdf),
    "csv": ("CSV transaction export below", _text_from_csv),
    "xlsx": ("spreadsheet of transactions below", _text_from_excel),
    "xls": ("spreadsheet of transactions below", _text_from_excel),
}


def _run_extract(messages: list, model: str) -> _ExtractedTxns:
    resp = ollama.chat(
        model=model,
        messages=messages,
        format=_ExtractedTxns.model_json_schema(),
        options={"temperature": 0},
    )
    return _ExtractedTxns.model_validate_json(resp.message.content)


def _normalize(parsed: _ExtractedTxns) -> list:
    valid = set(data.CATEGORY_OPTIONS)
    rows = []
    for txn in parsed.transactions:
        category = txn.category.strip() if txn.category.strip() in valid else ""
        rows.append([txn.date.strip(), txn.description.strip(), float(txn.amount), category])
    return rows


def _extension(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def classify_document(*, filename: str, blob: bytes) -> dict:
    """Extract and categorize transactions from an uploaded file.

    Returns {"rows": [[date, description, amount, category], ...], "error": str | None}.
    """
    if ollama is None:
        return {"rows": [], "error": "AI is offline — install & start Ollama, then try again."}

    extension = _extension(filename)
    try:
        if extension in _IMAGE_TYPES:
            prompt = _EXTRACT_PROMPT.format(
                source="receipt or statement in the attached image",
                categories=_category_list(),
            )
            parsed = _run_extract(
                [{"role": "user", "content": prompt, "images": [blob]}], VISION_MODEL
            )
        elif extension in _TEXT_EXTRACTORS:
            label, extractor = _TEXT_EXTRACTORS[extension]
            text = extractor(blob).strip()
            if not text:
                return {"rows": [], "error": "Couldn't read any text from that file."}
            prompt = (
                _EXTRACT_PROMPT.format(source=label, categories=_category_list())
                + "\n\n# DOCUMENT\n"
                + text[:_MAX_DOC_CHARS]
            )
            parsed = _run_extract([{"role": "user", "content": prompt}], CHAT_MODEL)
        else:
            return {"rows": [], "error": f"Unsupported file type: .{extension}"}
    except Exception as exc:
        return {"rows": [], "error": f"Couldn't classify that document ({exc.__class__.__name__})."}

    return {"rows": _normalize(parsed), "error": None}
