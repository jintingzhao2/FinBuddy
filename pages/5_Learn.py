import streamlit as st

from finbuddy import data
from finbuddy import llm
from finbuddy import ui

ui.configure("Learn · FinBuddy", "📚")


def lesson_cta(lesson: dict) -> str:
    progress = lesson.get("progress", 0)
    if progress >= 100:
        return "Review lesson"
    return "Continue" if progress else "Start lesson"


with ui.page_layout():
    header_col, link_col = st.columns([4, 1], vertical_alignment="center")
    with header_col:
        ui.page_header(
            title="Financial Literacy",
            subtitle="Short, jargon-free lessons to level up your money skills.",
        )
    link_col.markdown(
        '<div style="text-align:right;"><a class="fb-link" href="#">View all topics →</a></div>',
        unsafe_allow_html=True,
    )

    ui.spacer()

    columns = st.columns(2, gap="medium")
    for index, lesson in enumerate(data.LESSONS):
        with columns[index % 2]:
            st.markdown(ui.lesson_tile(lesson=lesson), unsafe_allow_html=True)
            st.button(lesson_cta(lesson), key=f"lesson_{index}", use_container_width=True)

    ui.spacer()
    with st.container(border=True):
        st.markdown(
            '<p class="fb-ctitle">🤖 Ask the AI Buddy about any finance topic</p>',
            unsafe_allow_html=True,
        )
        st.caption("Try one of these quick questions:")
        for question_col, question in zip(
            st.columns(len(llm.LEARN_QUESTIONS)), llm.LEARN_QUESTIONS
        ):
            question_col.button(question, key=f"learn_q_{question}", use_container_width=True)
        st.text_input(
            "ask", placeholder="Ask Fin a finance question…", label_visibility="collapsed"
        )
        st.caption("💡 For learning only — not financial advice.")
