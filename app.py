import streamlit as st

from finbuddy import data
from finbuddy import ui

ui.configure(title="FinBuddy", page_icon="💰")


def top_bar() -> None:
    left, mid, right = st.columns([3, 3, 1.4], vertical_alignment="center")
    left.markdown(
        '<div class="fb-top"><h1>Dashboard</h1>'
        f"<p>Welcome back, {data.USER['name']} 👋 Here's your money at a glance.</p></div>",
        unsafe_allow_html=True,
    )
    mid.text_input("search", placeholder="🔍  Search transactions...", label_visibility="collapsed")
    right.markdown(
        '<div style="text-align:right;font-size:1.3rem;">🔔 &nbsp; ❓</div>',
        unsafe_allow_html=True,
    )
    ui.spacer()


def _dashboard_top_row() -> None:
    top_left, top_right = st.columns(2, gap="medium")
    with top_left:
        st.markdown(
            ui.ring(
                score=data.HEALTH["score"], label=data.HEALTH["label"], delta=data.HEALTH["delta"]
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            ui.goal_card(saved=data.VACATION_GOAL["saved"], target=data.VACATION_GOAL["target"]),
            unsafe_allow_html=True,
        )
    with top_right:
        st.markdown(
            ui.budget_card(
                spent=data.WEEKLY_BUDGET["spent"],
                limit=data.WEEKLY_BUDGET["limit"],
                note=data.WEEKLY_BUDGET["note"],
            ),
            unsafe_allow_html=True,
        )
        st.markdown(ui.retirement_card(retirement=data.RETIREMENT), unsafe_allow_html=True)


def _dashboard_bottom_row() -> None:
    bottom_left, bottom_right = st.columns(2, gap="medium")
    with bottom_left:
        st.markdown(ui.spending_card(spending=data.SPENDING), unsafe_allow_html=True)
        st.markdown(ui.insights_card(insights=data.INSIGHTS), unsafe_allow_html=True)
    with bottom_right:
        st.markdown(ui.transactions_card(transactions=data.TRANSACTIONS), unsafe_allow_html=True)
        st.markdown(ui.tip_card(tip=data.TIP_OF_WEEK), unsafe_allow_html=True)


def dashboard() -> None:
    _dashboard_top_row()
    _dashboard_bottom_row()


with ui.page_layout():
    top_bar()
    dashboard()
