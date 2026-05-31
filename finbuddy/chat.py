import html
import re

import streamlit as st

from . import llm

TRANSCRIPT_HEIGHT = 360

_FEEDBACK_OPTIONS = [
    ("👍 Helpful", "helpful"),
    ("👎 Not helpful", "not_helpful"),
    ("⚠️ Inaccurate", "inaccurate"),
]


_MARKDOWN_RULES = [
    (r"\*\*(.+?)\*\*", r"<b>\1</b>"),
    (r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>"),
    (r"`(.+?)`", r"<code>\1</code>"),
]


def _format(text: str) -> str:
    rendered = html.escape(text)
    for pattern, replacement in _MARKDOWN_RULES:
        rendered = re.sub(pattern, replacement, rendered)
    return rendered.replace("\n", "<br>")


def _autoscroll() -> None:
    st.iframe(
        "<script>const d=window.parent.document;"
        "d.querySelectorAll('[data-testid=stVerticalBlock]').forEach(b=>{"
        "if(b.scrollHeight>b.clientHeight+5){b.scrollTop=b.scrollHeight;}});</script>",
        height=1,
    )


def _record_feedback(index: int, value: str) -> None:
    message = st.session_state.messages[index]
    message["feedback"] = value
    st.session_state.setdefault("feedback", [])
    st.session_state.feedback.append({"answer": message["content"], "rating": value})


def _feedback_thanks(value: str) -> None:
    chosen = next(label for label, option in _FEEDBACK_OPTIONS if option == value)
    st.markdown(
        f'<p class="fb-fb-thx">Thanks for the feedback — you marked this “{chosen}”. 💚</p>',
        unsafe_allow_html=True,
    )


def _feedback_buttons(index: int) -> None:
    st.markdown('<p class="fb-fb-lab">WAS THIS HELPFUL?</p>', unsafe_allow_html=True)
    for column, (label, value) in zip(st.columns(len(_FEEDBACK_OPTIONS)), _FEEDBACK_OPTIONS):
        if column.button(label, key=f"fb_{index}_{value}", use_container_width=True):
            _record_feedback(index=index, value=value)
            st.rerun()


def _feedback_row(index: int, message: dict) -> None:
    if message.get("feedback"):
        _feedback_thanks(message["feedback"])
    else:
        _feedback_buttons(index)


def _render_steps(steps: list) -> None:
    with st.expander("🔎  How I got this"):
        rows = "".join(
            f'<div class="fb-step"><span class="fb-stepn">{step_number}</span>'
            f"<span>{_format(step)}</span></div>"
            for step_number, step in enumerate(steps, 1)
        )
        st.markdown(f'<div class="fb-steps">{rows}</div>', unsafe_allow_html=True)


def _render_bubble(message: dict) -> None:
    css_class = "fb-me" if message["role"] == "user" else "fb-ai"
    st.markdown(
        f'<div class="fb-msg {css_class}">{_format(message["content"])}</div>',
        unsafe_allow_html=True,
    )


def _render_message(message: dict, index: int) -> None:
    _render_bubble(message)
    if message["role"] != "assistant":
        return
    if message.get("steps"):
        _render_steps(message["steps"])
    _feedback_row(index=index, message=message)


def _init_state() -> None:
    st.session_state.setdefault("messages", list(llm.SEED_CHAT))
    st.session_state.setdefault("awaiting", False)


def _render_header() -> None:
    st.markdown('<div id="fb-chat-anchor"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="fb-chat-head"><div class="fb-chat-ava">🤖</div>'
        '<div><b>Fin, your AI buddy</b><br><span><span class="fb-dot"></span>'
        "Online · AI enabled</span></div></div>",
        unsafe_allow_html=True,
    )


def _render_transcript() -> "st.delta_generator.DeltaGenerator":
    box = st.container(height=TRANSCRIPT_HEIGHT, border=True)
    with box:
        for index, message in enumerate(st.session_state.messages):
            _render_message(message=message, index=index)
        _autoscroll()
    return box


def _resolve_pending_reply(box) -> None:
    with box:
        st.markdown(
            '<div class="fb-msg fb-ai fb-typing"><span></span><span></span><span></span></div>',
            unsafe_allow_html=True,
        )
    reply = llm.ask(st.session_state.messages)
    st.session_state.messages.append(
        {"role": "assistant", "content": reply["answer"], "steps": reply["steps"]}
    )
    st.session_state.awaiting = False
    st.rerun()


def _render_suggestions() -> str | None:
    st.markdown('<p class="fb-chip-lab">SUGGESTED QUESTIONS</p>', unsafe_allow_html=True)
    picked = None
    for suggestion_col, question in zip(
        st.columns(len(llm.SUGGESTED_QUESTIONS)), llm.SUGGESTED_QUESTIONS
    ):
        if suggestion_col.button(
            question, key=f"chip_{question}", use_container_width=True,
            disabled=st.session_state.awaiting,
        ):
            picked = question
    return picked


def _render_disclaimer() -> None:
    st.markdown(
        '<p class="fb-disc">Fin is for budgeting & literacy only — not financial advice.</p>',
        unsafe_allow_html=True,
    )


def _render_input() -> str | None:
    with st.form("chat_form", clear_on_submit=True, border=False):
        input_col, button_col = st.columns([4, 1.1], vertical_alignment="center")
        typed = input_col.text_input(
            "msg", placeholder="Ask Fin a question...", label_visibility="collapsed"
        )
        sent = button_col.form_submit_button("Send ➤", use_container_width=True, type="primary")
    return typed.strip() if sent and typed.strip() else None


def _submit(prompt: str | None) -> None:
    if prompt and not st.session_state.awaiting:
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.awaiting = True
        st.rerun()


def panel() -> None:
    _init_state()
    _render_header()
    box = _render_transcript()
    if st.session_state.awaiting:
        _resolve_pending_reply(box)
    picked = _render_suggestions()
    _render_disclaimer()
    typed = _render_input()
    _submit(typed or picked)
