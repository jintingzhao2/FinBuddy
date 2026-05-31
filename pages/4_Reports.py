import streamlit as st

from finbuddy import data
from finbuddy import llm
from finbuddy import ui

ui.configure("Reports · FinBuddy", "📈")

RETIREMENT_GOAL = 1_000_000


def project_nest_egg(
    current_balance: float, monthly_contribution: float, years: int, annual_return_pct: float
):
    months = max(0, years) * 12
    monthly_rate = annual_return_pct / 100 / 12
    growth = (1 + monthly_rate) ** months
    current_grown = current_balance * growth
    contributions_grown = (
        monthly_contribution * ((growth - 1) / monthly_rate)
        if monthly_rate
        else monthly_contribution * months
    )
    return current_grown, contributions_grown


def monthly_summary_card(reports: dict) -> str:
    return (
        f'<div class="fb-card"><p class="fb-ctitle">Monthly Summary</p>'
        f'<div class="fb-big">${reports["total_spent"]:,}</div>'
        f'<div class="fb-sub" style="color:#d14343;">▲ ${reports["vs_last"]} more than last period</div>'
        f'<div class="fb-track"><div class="fb-fill amber" style="width:84%"></div></div>'
        f'<div class="fb-sub">${reports["budget_remaining"]} budget remaining</div></div>'
    )


_FORMULA_HELP = """
**Retirement Projection Formula** — rule-based, *not* AI-generated.

Your projected balance has **two parts** that both compound until retirement:

$$FV = \\underbrace{PV \\times (1+r)^{n}}_{\\text{money already invested}} \\; + \\; \\underbrace{PMT \\times \\dfrac{(1+r)^{n} - 1}{r}}_{\\text{future monthly contributions}}$$

| Variable | Meaning |
|---|---|
| `PV` | amount you've already invested today |
| `PMT` | your monthly contribution |
| `r` | monthly return = annual return ÷ 12 |
| `n` | months until retirement = (retirement age − current age) × 12 |

**Worked example** — $80,000 invested, $2,000/mo, 7% annual, age 25 → 60 (n = 420):
- `r` = 0.07 ÷ 12 ≈ 0.00583, and `(1+r)ⁿ` ≈ 11.5
- Already invested: 80,000 × 11.5 ≈ **$0.9M**
- Contributions: 2,000 × (11.5 − 1) ÷ 0.00583 ≈ **$3.6M**
- **Total ≈ $4.5M**

**Assumptions & limits:** a constant return every month, no inflation
adjustment, and no taxes/fees. It's an illustration for learning — not
financial advice.
            """


def _how_calculated_popover() -> None:
    with st.popover("ℹ️ How it's calculated (rule-based, not AI)", use_container_width=False):
        st.markdown(_FORMULA_HELP)


def _projection_title() -> None:
    title_col, info_col = st.columns([1, 3], vertical_alignment="center", gap="small")
    title_col.markdown(
        '<p class="fb-ctitle" style="margin:0;white-space:nowrap;">Retirement Projection</p>',
        unsafe_allow_html=True,
    )
    with info_col:
        _how_calculated_popover()
    st.caption(
        "🧮 Rule-based estimate from a fixed formula — **not AI-generated**, and not financial advice."
    )


def _projection_inputs():
    age_col, retire_col, invested_col, monthly_col, return_col = st.columns(5)
    return (
        age_col.number_input("Current age", min_value=18, max_value=80, value=data.USER["age"]),
        retire_col.number_input(
            "Retirement age", min_value=40, max_value=90, value=data.RETIREMENT["retire_age"]
        ),
        invested_col.number_input(
            "Current invested ($)", min_value=0, max_value=10_000_000,
            value=data.RETIREMENT["current"], step=1000,
        ),
        monthly_col.number_input(
            "Monthly saving ($)", min_value=0, max_value=100_000,
            value=data.RETIREMENT["monthly"], step=100,
        ),
        return_col.number_input(
            "Annual return (%)", min_value=0.0, max_value=20.0, value=7.0, step=0.5
        ),
    )


def _verdict(projected_total: float) -> str:
    if projected_total >= RETIREMENT_GOAL:
        return "<p>🎉 You're on pace to <b>exceed your $1M goal</b> — you could even retire earlier!</p>"
    return (
        f"<p>You'd reach <b>${projected_total:,.0f}</b> of your $1M goal. "
        "Bumping your monthly saving gets you there faster.</p>"
    )


def _projection_card(current_grown: float, contributions_grown: float, retirement_age: int) -> str:
    projected_total = current_grown + contributions_grown
    return (
        f'<div class="fb-card fb-greenc" style="margin-top:.6rem;">'
        f'<span class="fb-pill">Projected nest egg at {retirement_age}</span>'
        f'<div class="fb-big" style="color:#1f5a37;">${projected_total:,.0f}</div>'
        f'<p class="fb-sub" style="color:#1f5a37;margin:.1rem 0 .3rem;">'
        f"${current_grown:,.0f} from money already invested · "
        f"${contributions_grown:,.0f} from future contributions</p>"
        f"{_verdict(projected_total)}</div>"
    )


def retirement_projection() -> None:
    _projection_title()
    with st.container(border=True):
        current_age, retirement_age, current_invested, monthly_saving, annual_return = (
            _projection_inputs()
        )
        current_grown, contributions_grown = project_nest_egg(
            current_balance=current_invested,
            monthly_contribution=monthly_saving,
            years=retirement_age - current_age,
            annual_return_pct=annual_return,
        )
        st.markdown(
            _projection_card(
                current_grown=current_grown,
                contributions_grown=contributions_grown,
                retirement_age=retirement_age,
            ),
            unsafe_allow_html=True,
        )


with ui.page_layout():
    reports = data.REPORTS

    header_col, range_col = st.columns([3, 2], vertical_alignment="center")
    with header_col:
        ui.page_header(
            title="Spending Reports", subtitle="Where your money went, summarized by Fin."
        )
    range_col.radio(
        "range",
        ["This Month", "Last Month", "3 Months"],
        horizontal=True,
        label_visibility="collapsed",
    )

    ui.spacer()

    left_col, right_col = st.columns([1.5, 1], gap="medium")
    with left_col:
        st.markdown(
            ui.donut_card(
                title="Spending by Category",
                center=f"${reports['total_spent']:,}",
                segments=data.REPORT_CATEGORIES,
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            ui.trend_card(title="Monthly Spending Trend", series=data.MONTHLY_TREND),
            unsafe_allow_html=True,
        )
    with right_col:
        st.markdown(monthly_summary_card(reports=reports), unsafe_allow_html=True)
        st.markdown(
            f'<div class="fb-card fb-blue"><p class="fb-ctitle">🤖 AI Weekly Summary</p>'
            f"<p>{llm.REPORT_SUMMARY}</p></div>",
            unsafe_allow_html=True,
        )

    retirement_projection()
