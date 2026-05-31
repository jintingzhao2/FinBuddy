import streamlit as st

from finbuddy import data
from finbuddy import ui

ui.configure("Settings · FinBuddy", "⚙️")


def _confirm_destructive(title: str, warning: str, confirm_label: str, done_message: str) -> None:
    st.markdown(f"⚠️ {warning}")
    cancel_col, confirm_col = st.columns(2)
    if cancel_col.button("Cancel", use_container_width=True, key=f"cancel_{title}"):
        st.rerun()
    if confirm_col.button(
        confirm_label, type="primary", use_container_width=True, key=f"confirm_{title}"
    ):
        st.session_state["_toast"] = done_message
        st.rerun()


@st.dialog("Delete All My Data?")
def delete_data_dialog() -> None:
    _confirm_destructive(
        title="data",
        warning="This will permanently delete all your transactions, goals, and history. "
        "Your account will stay active but start fresh.",
        confirm_label="Yes, Delete My Data",
        done_message="All data deleted (demo)",
    )


@st.dialog("Delete Your Account?")
def delete_account_dialog() -> None:
    _confirm_destructive(
        title="account",
        warning="This will permanently delete your account and all associated data including "
        "transactions, goals and history. This cannot be undone.",
        confirm_label="Yes, Delete My Account",
        done_message="Account deleted (demo)",
    )


def profile_card() -> None:
    with st.container(border=True):
        st.markdown('<p class="fb-ctitle">Profile</p>', unsafe_allow_html=True)
        info_col, edit_col = st.columns([4, 1.3], vertical_alignment="center")
        info_col.markdown(
            f'<div class="fb-user" style="border:none;padding:.2rem .2rem;">'
            f'<div class="fb-avatar" style="width:46px;height:46px;font-size:1rem;">{data.USER["initials"]}</div>'
            f'<div><div class="fb-tname" style="font-size:1.05rem;">{data.USER["name"]} Z.</div>'
            f'<div class="fb-tsub">jz871@drexel.edu</div></div></div>',
            unsafe_allow_html=True,
        )
        edit_col.button("Edit Profile", use_container_width=True)


def preferences_card() -> None:
    with st.container(border=True):
        st.markdown('<p class="fb-ctitle">Preferences</p>', unsafe_allow_html=True)
        st.number_input("Weekly Budget Limit ($)", 0, 100000, data.WEEKLY_BUDGET["limit"], step=50)
        st.toggle("Budget Alerts", value=True)
        st.caption("Get notified when you reach 80% of your budget.")
        st.radio("AI Buddy Tone", ["Encouraging", "Neutral", "Strict"], horizontal=True)
        st.caption("Choose how Fin talks to you.")
        st.toggle("Show XAI Explanations", value=True)
        st.caption('Show the step-by-step "How I got this" reasoning under Fin\'s answers.')


def _data_row(title: str, description: str, color: str = "#1f2430") -> None:
    st.markdown(
        f'<b style="color:{color};">{title}</b><div class="fb-sub">{description}</div>',
        unsafe_allow_html=True,
    )


def _privacy_row(title: str, description: str, color: str = "#1f2430"):
    info_col, action_col = st.columns([4, 1.4], vertical_alignment="center")
    with info_col:
        _data_row(title=title, description=description, color=color)
    return action_col


def _delete_row(title: str, description: str, dialog, color: str = "#1f2430") -> None:
    action_col = _privacy_row(title=title, description=description, color=color)
    if action_col.button(title, use_container_width=True):
        dialog()


def privacy_card() -> None:
    with st.container(border=True):
        st.markdown('<p class="fb-ctitle">Privacy &amp; Data</p>', unsafe_allow_html=True)
        export_action = _privacy_row(
            title="Export Data",
            description="Download all your transactions and goals as a CSV file.",
        )
        export_action.download_button(
            "Export CSV",
            data="date,store,amount,category\n",
            file_name="finbuddy.csv",
            use_container_width=True,
        )
        st.divider()
        _delete_row(
            title="Delete My Data",
            description="Wipe transactions, goals and history but keep your account.",
            dialog=delete_data_dialog,
        )
        st.divider()
        _delete_row(
            title="Delete Account",
            description="Permanently delete your account and everything in it.",
            dialog=delete_account_dialog,
            color="#d14343",
        )


with ui.page_layout():
    ui.page_header(title="Settings", subtitle="Manage your account, preferences and data.")
    ui.spacer()

    if toast := st.session_state.pop("_toast", None):
        st.toast(toast)

    profile_card()
    preferences_card()
    privacy_card()
