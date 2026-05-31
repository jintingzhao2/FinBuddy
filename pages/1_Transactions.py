import streamlit as st

from finbuddy import data
from finbuddy import llm
from finbuddy import ui

ui.configure("Transactions · FinBuddy", "💳")

UPLOAD_MODES = [
    {"mode": "PDF", "label": "📄  PDF", "file_types": ["pdf"]},
    {"mode": "Excel", "label": "📊  Excel", "file_types": ["xlsx", "xls", "csv"]},
    {"mode": "Photo", "label": "📷  Photo", "file_types": ["png", "jpg", "jpeg", "webp"]},
    {"mode": "Manual", "label": "✏️  Manual Entry", "file_types": None},
]
UPLOAD_PROMPTS = {
    "PDF": "Upload a PDF bank statement",
    "Excel": "Upload an Excel or CSV export",
    "Photo": "Upload a photo of a statement or receipt",
}
REVIEW_COLUMNS = [1, 3, 1.4, 2.4, 1.2]


def _manual_entry_fields():
    date_col, description_col, amount_col = st.columns([1.2, 2.2, 1.2])
    date = date_col.date_input("Date", format="MM/DD/YYYY")
    description = description_col.text_input(
        "Store / Description", placeholder="e.g. Trader Joe's"
    )
    amount = amount_col.number_input("Amount ($)", min_value=0.0, step=1.0, format="%.2f")
    type_col, category_col = st.columns([1.4, 2.2])
    entry_type = type_col.selectbox("Type", ["Expense", "Income"])
    category = category_col.selectbox("Category", data.CATEGORY_OPTIONS)
    return date, description, amount, entry_type, category


def _save_manual_entry(date, description, amount, entry_type, category) -> None:
    if not description.strip() or amount == 0:
        st.warning("Enter a description and a non-zero amount.")
        return
    signed_amount = amount if entry_type == "Income" else -amount
    st.session_state.manual_txns.append(
        (date.strftime("%m/%d/%Y"), description.strip(), signed_amount, category)
    )
    st.success(
        f"Added {description.strip()} (${signed_amount:,.2f}) — see it in the review table below."
    )


def _manual_entry_form() -> None:
    with st.form("manual_txn", clear_on_submit=True, border=False):
        date, description, amount, entry_type, category = _manual_entry_fields()
        submitted = st.form_submit_button(
            "➕ Add transaction", type="primary", use_container_width=True
        )
    if submitted:
        _save_manual_entry(
            date=date,
            description=description,
            amount=amount,
            entry_type=entry_type,
            category=category,
        )


def _dropzone() -> None:
    st.markdown(
        '<div style="text-align:center;padding:1.4rem 1rem;border:2px dashed #d8dde6;'
        'border-radius:14px;color:#9aa0ad;">'
        '<div style="font-size:2.2rem;">📥</div>'
        '<div style="font-weight:700;color:#5a616f;margin-top:.4rem;">'
        "Drop your bank statement or transactions here</div>"
        '<div class="fb-sub">Supports PDF, Excel, CSV, or receipt photos</div></div>',
        unsafe_allow_html=True,
    )


def _mode_buttons() -> None:
    for column, upload_mode in zip(st.columns(4), UPLOAD_MODES):
        is_active = st.session_state.txn_mode == upload_mode["mode"]
        if column.button(
            upload_mode["label"],
            use_container_width=True,
            key=f"mode_{upload_mode['mode']}",
            type="primary" if is_active else "secondary",
        ):
            st.session_state.txn_mode = upload_mode["mode"]
            st.rerun()


def _process_upload(uploaded) -> None:
    if uploaded is None or st.session_state.get("processed_file_id") == uploaded.file_id:
        return
    with st.spinner(f"🤖 Reading {uploaded.name} and classifying transactions…"):
        result = llm.classify_document(filename=uploaded.name, blob=uploaded.getvalue())
    st.session_state.processed_file_id = uploaded.file_id
    if result["error"]:
        st.error(result["error"])
    elif not result["rows"]:
        st.warning("No transactions found in that document.")
    else:
        st.session_state.extracted_txns = result["rows"]
        st.success(f"Classified {len(result['rows'])} transaction(s) — review them below.")


def _mode_input() -> None:
    active_mode = st.session_state.txn_mode
    file_types = next(m["file_types"] for m in UPLOAD_MODES if m["mode"] == active_mode)
    if file_types is None:
        _manual_entry_form()
    else:
        uploaded = st.file_uploader(
            UPLOAD_PROMPTS[active_mode], type=file_types, key=f"upl_{active_mode}"
        )
        _process_upload(uploaded)


def upload_card() -> None:
    st.session_state.setdefault("txn_mode", "PDF")
    with st.container(border=True):
        st.markdown('<p class="fb-ctitle">Upload Transactions</p>', unsafe_allow_html=True)
        _dropzone()
        ui.spacer(0.6)
        _mode_buttons()
        ui.spacer()
        _mode_input()
        st.caption("🔒 Privacy first — AI runs locally; your statements never leave your computer.")


def _review_header() -> None:
    labels = ["Date", "Store / Description", "Amount", "Category", "Action"]
    for header_cell, label in zip(st.columns(REVIEW_COLUMNS), labels):
        header_cell.markdown(
            f'<p class="fb-ctitle" style="margin:0;">{label}</p>', unsafe_allow_html=True
        )


def _category_selectbox(row, index: int, suggested_category: str) -> None:
    default_index = (
        data.CATEGORY_OPTIONS.index(suggested_category)
        if suggested_category in data.CATEGORY_OPTIONS
        else 0
    )
    row[3].selectbox(
        "category",
        data.CATEGORY_OPTIONS,
        index=default_index,
        key=f"cat_{index}",
        label_visibility="collapsed",
        placeholder="Select category…",
    )


def _review_row(index: int, date: str, store: str, amount: float, suggested_category: str) -> bool:
    row = st.columns(REVIEW_COLUMNS, vertical_alignment="center")
    row[0].write(date)
    needs_review = suggested_category == ""
    row[1].markdown(f"**{store}**" + ("  \n:orange[⚠ needs review]" if needs_review else ""))
    row[2].markdown(f":{'red' if amount < 0 else 'green'}[${amount:,.2f}]")
    _category_selectbox(row=row, index=index, suggested_category=suggested_category)
    return row[4].checkbox("OK", value=not needs_review, key=f"ok_{index}")


def review_table(rows: list) -> int:
    with st.container(border=True):
        _review_header()
        st.divider()
        return sum(
            _review_row(
                index=index,
                date=date,
                store=store,
                amount=amount,
                suggested_category=suggested_category,
            )
            for index, (date, store, amount, suggested_category) in enumerate(rows)
        )


with ui.page_layout():
    st.session_state.setdefault("manual_txns", [])
    st.session_state.setdefault("extracted_txns", list(data.EXTRACTED))

    ui.page_header(
        title="Transactions", subtitle="Upload or enter transactions — review before saving."
    )
    ui.spacer()

    upload_card()

    rows = list(st.session_state.extracted_txns) + st.session_state.manual_txns
    ui.spacer(0.6)
    st.markdown(
        '<p class="fb-ctitle">Review &amp; Confirm AI-Extracted Data</p>', unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="fb-sub" style="margin-bottom:.6rem;">{len(rows)} to review · '
        "check or fix the category, then save</div>",
        unsafe_allow_html=True,
    )
    confirmed = review_table(rows)

    ui.spacer()
    _, confirm_col, save_col = st.columns([5, 1.4, 1.8])
    confirm_col.button("Confirm All", use_container_width=True)
    if save_col.button("Save Transactions", type="primary", use_container_width=True):
        st.success(f"Saved {confirmed} transaction(s)! (demo)")
