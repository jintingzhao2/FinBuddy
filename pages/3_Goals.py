import streamlit as st

from finbuddy import data
from finbuddy import llm
from finbuddy import ui

ui.configure("Goals · FinBuddy", "🎯")

GOAL_ICONS = ["🎯", "💰", "✈️", "💻", "🏠", "🚗", "🎓", "🛟", "💳"]


def _goal_form_fields():
    name = st.text_input("Goal name", placeholder="e.g. Emergency Fund")
    target_col, saved_col = st.columns(2)
    target = target_col.number_input("Target amount ($)", min_value=1, value=1000, step=100)
    saved = saved_col.number_input("Already saved ($)", min_value=0, value=0, step=50)
    due_col, type_col = st.columns(2)
    due = due_col.text_input("Target date", placeholder="e.g. Dec 2026")
    tag = type_col.selectbox("Type", ["Short-term", "Long-term", "Debt"])
    icon = st.selectbox("Icon", GOAL_ICONS)
    return name, target, saved, due, tag, icon


def _create_goal(name, target, saved, due, tag, icon) -> None:
    if not name.strip():
        st.warning("Give your goal a name first.")
        return
    st.session_state.goals.append(
        {
            "name": name.strip(),
            "tag": tag,
            "saved": int(saved),
            "target": int(target),
            "due": due.strip() or "—",
            "icon": icon,
            "accent": "red" if tag == "Debt" else "green",
        }
    )
    st.rerun()


@st.dialog("Add a new goal")
def add_goal_dialog() -> None:
    name, target, saved, due, tag, icon = _goal_form_fields()
    if st.button("Create goal", type="primary", use_container_width=True):
        _create_goal(name=name, target=target, saved=saved, due=due, tag=tag, icon=icon)


with ui.page_layout():
    st.session_state.setdefault("goals", [dict(goal) for goal in data.GOALS])

    header_col, add_col = st.columns([4, 1.4], vertical_alignment="center")
    with header_col:
        ui.page_header(
            title="My Goals", subtitle="Set targets, track progress, and let Fin keep you on pace."
        )
    if add_col.button("➕  Add goal", use_container_width=True, key="add_top"):
        add_goal_dialog()

    ui.spacer()

    columns = st.columns(2, gap="medium")
    for index, goal in enumerate(st.session_state.goals):
        columns[index % 2].markdown(ui.goal_tile(goal=goal), unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown(
            '<div style="text-align:center;color:#9aa0ad;padding:.3rem;">'
            '<div style="font-size:1.8rem;line-height:1;">➕</div>'
            '<div class="fb-sub" style="margin-top:.2rem;">Set a new savings goal</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("➕  Add Goal", type="primary", use_container_width=True, key="add_bottom"):
            add_goal_dialog()

    st.markdown(
        f'<div class="fb-card fb-greenc"><span class="fb-pill">🤖 AI Goal Advice</span>'
        f"<p>{llm.GOAL_ADVICE}</p></div>",
        unsafe_allow_html=True,
    )
