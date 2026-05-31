from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import streamlit as st

from . import chat
from . import data

CSS_FILE = Path(__file__).parent / "static" / "finbuddy.css"


@lru_cache(maxsize=1)
def _css() -> str:
    return f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>"


def inject_css() -> None:
    st.markdown(_css(), unsafe_allow_html=True)


def spacer(rem: float = 0.4) -> None:
    st.markdown(f"<div style='height:{rem}rem'></div>", unsafe_allow_html=True)


def _track(percent: int, accent: str = "") -> str:
    fill = "fb-fill" + (f" {accent}" if accent else "")
    return f'<div class="fb-track"><div class="{fill}" style="width:{percent}%"></div></div>'


def ring(score: int, label: str, delta: str) -> str:
    percent = max(0, min(100, score))
    return f"""
<div class="fb-card">
  <p class="fb-ctitle">Financial Health Score</p>
  <div class="fb-ring-wrap">
    <div class="fb-ring" style="background:conic-gradient(var(--green) {percent}%, #eef0f3 0);">
      <div class="fb-ring-inner"><b>{score}</b><span>/ 100</span></div>
    </div>
    <div>
      <div class="fb-good">{label}</div>
      <div class="fb-sub">{delta}</div>
    </div>
  </div>
</div>"""


def budget_card(spent: int, limit: int, note: str) -> str:
    percent = round(spent / limit * 100)
    return f"""
<div class="fb-card">
  <div class="fb-row"><p class="fb-ctitle">Weekly Budget</p><span class="fb-sub">{percent}%</span></div>
  <div class="fb-big">${spent:,}<small> / ${limit:,}</small></div>
  {_track(percent=percent, accent="amber")}
  <div class="fb-sub">⚠️ {note}</div>
</div>"""


def retirement_card(retirement: dict) -> str:
    return f"""
<div class="fb-card fb-blue">
  <p class="fb-ctitle">💡 Retirement Tip</p>
  <p>You're <b>{retirement["progress_pct"]}%</b> of the way to your {retirement["target"]} retirement goal!
  Keep contributing <b>${retirement["monthly"]:,}/month</b> to retire by {retirement["retire_age"]}. 🎯</p>
</div>"""


def goal_card(saved: int, target: int) -> str:
    percent = round(saved / target * 100)
    return f"""
<div class="fb-card">
  <div class="fb-row"><p class="fb-ctitle">✈️ Vacation Goal</p><span class="fb-sub">{percent}%</span></div>
  <div class="fb-big">${saved:,}<small> / ${target:,} saved</small></div>
  {_track(percent=percent)}
</div>"""


def _transaction_row(name: str, sublabel: str, date: str, amount: float, icon: str, kind: str) -> str:
    signed_amount = f"${amount:+,.2f}".replace("$-", "-$")
    return (
        f'<div class="fb-txn"><div class="fb-tico">{icon}</div>'
        f'<div><div class="fb-tname">{name}</div>'
        f'<div class="fb-tsub">{sublabel} · {date}</div></div>'
        f'<div class="fb-tamt {kind}">{signed_amount}</div></div>'
    )


def transactions_card(transactions: list) -> str:
    rows = "".join(
        _transaction_row(
            name=name, sublabel=sublabel, date=date, amount=amount, icon=icon, kind=kind
        )
        for name, sublabel, date, amount, icon, kind in transactions
    )
    return f'<div class="fb-card"><p class="fb-ctitle">Recent Transactions</p>{rows}</div>'


def spending_card(spending: list) -> str:
    return trend_card(title="Spending This Month by Category", series=spending)


def tip_card(tip: dict) -> str:
    return f"""
<div class="fb-card fb-greenc">
  <span class="fb-pill">Tip of the Week</span>
  <p class="fb-ctitle">{tip["title"]}</p>
  <p>{tip["body"]}</p>
  <a class="fb-link" href="#">Read more →</a>
</div>"""


def _insight_row(icon: str, name: str, description: str, kind: str) -> str:
    return (
        f'<div class="fb-ins"><div class="fb-ibadge {kind}">{icon}</div>'
        f'<div><div class="fb-iname">{name}</div>'
        f'<div class="fb-idesc">{description}</div></div></div>'
    )


def insights_card(insights: list) -> str:
    rows = "".join(
        _insight_row(icon=icon, name=name, description=description, kind=kind)
        for icon, name, description, kind in insights
    )
    return f'<div class="fb-card"><p class="fb-ctitle">🤖 AI Insights</p>{rows}</div>'


NAV = [
    (
        "MAIN",
        [
            ("app.py", "📊  Dashboard"),
            ("pages/1_Transactions.py", "💳  Transactions"),
            ("pages/3_Goals.py", "🎯  Goals"),
            ("pages/4_Reports.py", "📈  Reports"),
            ("pages/5_Learn.py", "📚  Learn"),
        ],
    ),
    (
        "ACCOUNT",
        [
            ("pages/6_Settings.py", "⚙️  Settings"),
        ],
    ),
]


def _sidebar_brand() -> None:
    st.markdown(
        '<div class="fb-brand"><div class="fb-logo">F</div>'
        "<div><b>FinBuddy</b><span>AI Financial Buddy</span></div></div>",
        unsafe_allow_html=True,
    )


def _sidebar_nav() -> None:
    for head, items in NAV:
        st.markdown(f'<p class="fb-navhead">{head}</p>', unsafe_allow_html=True)
        for target, label in items:
            st.page_link(target, label=label, use_container_width=True)


def _sidebar_user() -> None:
    st.markdown(
        f'<div class="fb-user"><div class="fb-avatar">{data.USER["initials"]}</div>'
        f'<div><div class="fb-tname">{data.USER["name"]}</div></div></div>',
        unsafe_allow_html=True,
    )


def sidebar() -> None:
    with st.sidebar:
        _sidebar_brand()
        _sidebar_nav()
        _sidebar_user()


def page_header(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="fb-top"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def _bar(label: str, amount: float, peak_amount: float, tallest_label: str) -> str:
    height_pct = round(amount / peak_amount * 100)
    dim_class = "" if label == tallest_label else "dim"
    return (
        f'<div class="fb-bcol"><div class="fb-bar {dim_class}" style="height:{height_pct}%"></div>'
        f'<div class="fb-blab">{label}</div></div>'
    )


def trend_card(title: str, series: list) -> str:
    peak_amount = max((amount for _, amount in series), default=1) or 1
    tallest_label = max(series, key=lambda item: item[1])[0] if series else None
    bars = "".join(
        _bar(label=label, amount=amount, peak_amount=peak_amount, tallest_label=tallest_label)
        for label, amount in series
    )
    return f'<div class="fb-card"><p class="fb-ctitle">{title}</p><div class="fb-chart">{bars}</div></div>'


def _donut_legend_row(label: str, amount: int, color: str, percent: int) -> str:
    return (
        f'<div class="fb-row" style="margin:.3rem 0;">'
        f'<span style="font-size:.84rem;color:var(--ink);">'
        f'<span style="display:inline-block;width:9px;height:9px;border-radius:3px;'
        f'background:{color};margin-right:.45rem;"></span>{label}</span>'
        f'<span class="fb-sub">${amount:,} · {percent}%</span></div>'
    )


def _donut_gradient_and_legend(segments: list, total_amount: float):
    stops, legend, cumulative = [], "", 0.0
    for label, amount, color in segments:
        start_pct, cumulative = cumulative / total_amount * 100, cumulative + amount
        stops.append(f"{color} {start_pct:.1f}% {cumulative / total_amount * 100:.1f}%")
        legend += _donut_legend_row(
            label=label, amount=amount, color=color, percent=round(amount / total_amount * 100)
        )
    return ", ".join(stops), legend


def donut_card(title: str, center: str, segments: list) -> str:
    total_amount = sum(amount for _, amount, _ in segments) or 1
    gradient, legend = _donut_gradient_and_legend(segments=segments, total_amount=total_amount)
    return f"""
<div class="fb-card"><p class="fb-ctitle">{title}</p>
  <div style="display:flex;align-items:center;gap:1.2rem;">
    <div class="fb-ring" style="width:120px;height:120px;background:conic-gradient({gradient});">
      <div class="fb-ring-inner" style="width:80px;height:80px;">
        <b style="font-size:1.2rem;">{center}</b><span>spent</span></div>
    </div>
    <div style="flex:1;">{legend}</div>
  </div>
</div>"""


def goal_tile(goal: dict) -> str:
    percent = min(100, round(goal["saved"] / goal["target"] * 100))
    accent = goal.get("accent", "green")
    track_accent = accent if accent in ("amber", "red") else ""
    return f"""
<div class="fb-goal">
  <div class="fb-goal-head">
    <div class="fb-goal-ico {accent}">{goal["icon"]}</div>
    <div><div class="fb-goal-name">{goal["name"]}</div>
      <div class="fb-goal-tag">{goal["tag"]} · Due {goal["due"]}</div></div>
    <div class="fb-goal-pct {accent}">{percent}%</div>
  </div>
  <div class="fb-big" style="font-size:1.3rem;">${goal["saved"]:,}<small> / ${goal["target"]:,}</small></div>
  {_track(percent=percent, accent=track_accent)}
</div>"""


def _lesson_badge(lesson: dict) -> str:
    if lesson.get("progress", 0) >= 100:
        return '<span class="fb-tag done">✓ Completed</span>'
    if lesson.get("progress"):
        return f'<span class="fb-tag">{lesson["progress"]}% done</span>'
    return '<span class="fb-tag">Not started</span>'


def lesson_tile(lesson: dict) -> str:
    badge = _lesson_badge(lesson)
    return f"""
<div class="fb-lesson">
  <div class="fb-lesson-ico">{lesson["icon"]}</div>
  <h4>{lesson["title"]}</h4>
  <p>{lesson["desc"]}</p>
  <div><span class="fb-tag">{lesson["level"]}</span>
    <span class="fb-tag">⏱ {lesson["mins"]} min</span>{badge}</div>
</div>"""


chat_panel = chat.panel


def configure(title: str, page_icon: str) -> None:
    st.set_page_config(
        page_title=title,
        page_icon=page_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_css()


@contextmanager
def page_layout():
    sidebar()
    main, chat = st.columns([2.4, 1.05], gap="large")
    with chat:
        chat_panel()
    with main:
        yield
