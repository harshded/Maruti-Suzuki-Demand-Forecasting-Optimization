"""
Maruti Suzuki Operations Analytics, Production LP & OR Suite — Interactive App
==============================================================================
Executive Streamlit dashboard backed by verified public Maruti Suzuki monthly
dispatch data (FY2024-25 & FY2025-26) and zero-dependency Python solvers in
`scripts/maruti_ops_analytics.py` and `scripts/or_models_reference.py`.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
DATA_PATH = ROOT_DIR / "data" / "maruti_suzuki_monthly_sales_fy25_fy26.csv"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from maruti_ops_analytics import (  # noqa: E402
    compute_eoq,
    compute_error_metrics,
    forecast_esm,
    forecast_holt,
    forecast_linear_regression,
    forecast_sma,
    forecast_wma,
    load_sales_data,
    optimize_esm_alpha,
    optimize_holt,
    solve_aggregate_production_lp,
)
from or_models_reference import solve_transportation, solve_tsp_exact  # noqa: E402


# ---------------------------------------------------------------------------
# Page Config & Theme-Adaptive Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Maruti Suzuki Operations Analytics & OR Suite",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.0rem;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.06);
        border: 1px solid rgba(128, 128, 128, 0.22);
        border-radius: 10px;
        padding: 0.8rem 1rem;
    }
    .section-card {
        background-color: rgba(128, 128, 128, 0.05);
        border: 1px solid rgba(128, 128, 128, 0.20);
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 0.75rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

PALETTE = {
    "blue": "#2563EB",
    "teal": "#0D9488",
    "amber": "#D97706",
    "red": "#DC2626",
    "purple": "#7C3AED",
    "slate": "#64748B",
    "cyan": "#0891B2",
    "emerald": "#059669",
}


def apply_plotly_theme(fig: go.Figure, height: int = 420) -> go.Figure:
    """Apply transparent backgrounds so Plotly adapts seamlessly to Dark & Light themes."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=16, t=48, b=24),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(gridcolor="rgba(128, 128, 128, 0.16)", zerolinecolor="rgba(128, 128, 128, 0.25)"),
        yaxis=dict(gridcolor="rgba(128, 128, 128, 0.16)", zerolinecolor="rgba(128, 128, 128, 0.25)"),
    )
    return fig


# ---------------------------------------------------------------------------
# Cached Reference Computations
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_baseline_data() -> Dict[str, object]:
    months, sales = load_sales_data(DATA_PATH)
    fy25_total = int(sum(sales[:12]))
    fy26_total = int(sum(sales[12:]))
    yoy_pct = round((fy26_total / fy25_total - 1.0) * 100.0, 2)

    sma_fit, sma_next = forecast_sma(sales, 3)
    sma_m = compute_error_metrics(sales, sma_fit)

    wma_fit, wma_next = forecast_wma(sales, (0.2, 0.3, 0.5))
    wma_m = compute_error_metrics(sales, wma_fit)

    esm50_fit, esm50_next = forecast_esm(sales, 0.50)
    esm50_m = compute_error_metrics(sales, esm50_fit)

    opt_alpha, esm_opt_fit, esm_opt_next, esm_opt_m = optimize_esm_alpha(sales)
    h_a, h_b, holt_fit, holt_horizon, holt_m = optimize_holt(sales)

    reg_int, reg_slope, reg_fit, reg_horizon = forecast_linear_regression(sales)
    reg_m = compute_error_metrics(sales, reg_fit)

    base_q1_demands = [round(v, 0) for v in holt_horizon]
    base_lp = solve_aggregate_production_lp(base_q1_demands)

    base_annual_demand = round(esm_opt_next, 1) * 12.0
    base_eoq = compute_eoq(
        annual_demand=base_annual_demand,
        ordering_cost=150_000.0,
        holding_cost_per_unit_yr=5_000.0,
    )

    return {
        "months": months,
        "sales": sales,
        "fy25_total": fy25_total,
        "fy26_total": fy26_total,
        "yoy_pct": yoy_pct,
        "sma": (sma_fit, sma_next, sma_m),
        "wma": (wma_fit, wma_next, wma_m),
        "esm50": (esm50_fit, esm50_next, esm50_m),
        "esm_opt": (opt_alpha, esm_opt_fit, esm_opt_next, esm_opt_m),
        "holt": (h_a, h_b, holt_fit, holt_horizon, holt_m),
        "reg": (reg_int, reg_slope, reg_fit, reg_horizon, reg_m),
        "base_q1_demands": base_q1_demands,
        "base_lp": base_lp,
        "base_eoq": base_eoq,
    }


base = get_baseline_data()
months: List[str] = base["months"]
sales: List[float] = base["sales"]
opt_alpha, _, esm_opt_next, esm_opt_m = base["esm_opt"]
h_a, h_b, holt_fit, holt_horizon, holt_m = base["holt"]
base_q1_demands: List[float] = base["base_q1_demands"]
base_lp: Dict[str, object] = base["base_lp"]
base_eoq: Dict[str, object] = base["base_eoq"]


# ---------------------------------------------------------------------------
# Header & Executive Overview KPIs
# ---------------------------------------------------------------------------
st.title("Maruti Suzuki Demand Forecasting, Production LP & OR Suite")
st.caption(
    "Verified 24-month Maruti Suzuki wholesale dispatches (Apr 2024 – Mar 2026) • "
    "Exact Two-Phase / Big-M Simplex Multi-Period LP with Shadow Prices • EOQ & Companion OR Solvers"
)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric(
    label="FY24–25 Total Sales",
    value=f"{base['fy25_total']:,}",
    delta="12 months (Apr 24 – Mar 25)",
    delta_color="off",
    help="Verified official Maruti Suzuki wholesale dispatches across FY2024–25.",
)
k2.metric(
    label="FY25–26 Total Sales",
    value=f"{base['fy26_total']:,}",
    delta=f"+{base['yoy_pct']:.2f}% YoY",
    help="Verified official Maruti Suzuki wholesale dispatches across FY2025–26 (+8.43% year-over-year growth).",
)
k3.metric(
    label="Best Forecasting Model",
    value=f"ESM (α = {opt_alpha:.2f})",
    delta=f"{esm_opt_m['MAPE_pct']:.2f}% MAPE",
    help="Lowest average percentage forecast error across all 6 benchmarked time-series models.",
)
k4.metric(
    label="Base LP Optimal Contribution",
    value=f"₹{base_lp['objective_inr_crore']:,.2f} Cr",
    delta="Q1 FY26–27 | 0 stockouts",
    help="Maximum 3-month net profit achieved by balancing regular production, overtime, and Month-2 pre-build inventory.",
)
k5.metric(
    label="Base EOQ Batch Size",
    value=f"{round(base_eoq['eoq_units']):,} units",
    delta=f"{base_eoq['orders_per_year']:.1f} orders/yr | ₹6.34 Cr/yr",
    delta_color="off",
    help="Economic Order Quantity minimizing combined annual setup/ordering and inventory holding costs.",
)

with st.expander("Quick Guide: How to Use This App & Key Concepts Explained", expanded=False):
    st.markdown(
        """
        **How to explore this operations simulator:**
        - **Tab 1 (Forecasting Lab):** Move the `α` slider to see how Exponential Smoothing reacts to recent sales trends compared to 5 other models.
        - **Tab 2 (Production LP):** Stress-test plant capacity, overtime limits, holding costs, or a `±15%` demand shock to see the optimal 3-month production plan and bottleneck shadow prices.
        - **Tab 3 (EOQ Calculator):** Adjust ordering cost, holding cost, and annual demand to find the lowest-cost replenishment batch size.
        - **Tab 4 (Companion OR Suite):** Explore exact solutions for Transportation, Profit Allocation, and 5-City Traveling Salesman (TSP) models.

        **Key concepts in plain English:**
        - **MAPE (%):** Average forecast error as a percentage of actual sales—lower is more accurate.
        - **Linear Programming (LP):** Finds the highest-profit production schedule while respecting capacity and storage limits.
        - **Shadow Price (₹/unit):** Extra profit earned if you expand a tight bottleneck (like Month-3 plant capacity) by one additional unit.
        - **EOQ:** The replenishment batch size where annual ordering cost and holding cost balance at minimum total spend.
        """
    )

st.divider()

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "1. Demand Forecasting Lab",
        "2. Production LP & Shadow-Price Simulator",
        "3. EOQ Trade-Off Calculator",
        "4. Companion OR Suite",
    ]
)


# ===========================================================================
# TAB 1 — DEMAND FORECASTING LAB
# ===========================================================================
with tab1:
    st.subheader("Interactive Exponential Smoothing (ESM) & 6-Model Benchmark")
    st.caption(
        "What this view shows: Compares 6 time-series models on 24 months of Maruti Suzuki sales so planners can pick the lowest-error forecast (lowest MAPE %)."
    )
    st.write(
        "Tune the smoothing constant **α** for Single Exponential Smoothing (`forecast_esm`) "
        "and compare live error metrics and Apr 2026 forecasts against all benchmark models."
    )

    c_ctrl, c_opt = st.columns([2, 3])
    with c_ctrl:
        user_alpha = st.slider(
            "ESM Smoothing Factor (α)",
            min_value=0.05,
            max_value=0.95,
            value=0.55,
            step=0.01,
            help="Higher α reacts faster to recent dispatch surges; α = 0.55 minimizes MAPE at 5.78%.",
        )
    with c_opt:
        st.info(
            f"**Verified Optimal Benchmark (`α = {opt_alpha:.2f}`):** "
            f"Apr 2026 Forecast = **{esm_opt_next:,.0f} units** | "
            f"MAPE = **{esm_opt_m['MAPE_pct']:.2f}%** | "
            f"MAD = **{esm_opt_m['MAD']:,.0f}** | "
            f"RMSE = **{esm_opt_m['RMSE']:,.0f}**"
        )

    esm_user_fit, esm_user_next = forecast_esm(sales, user_alpha)
    esm_user_m = compute_error_metrics(sales, esm_user_fit)

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(
        "Next Month Forecast (Apr 2026)",
        f"{esm_user_next:,.0f}",
        delta=f"{esm_user_next - esm_opt_next:+,.0f} vs optimal α=0.55",
        delta_color="off",
        help="Projected April 2026 wholesale volume using your chosen Exponential Smoothing α weight.",
    )
    m2.metric(
        "MAPE (%)",
        f"{esm_user_m['MAPE_pct']:.2f}%",
        delta=f"{esm_user_m['MAPE_pct'] - esm_opt_m['MAPE_pct']:+.2f}% vs 5.78%",
        delta_color="inverse",
        help="Mean Absolute Percentage Error—average forecast miss as a % of actual sales (lower is better).",
    )
    m3.metric(
        "MAD (Units)",
        f"{esm_user_m['MAD']:,.0f}",
        delta=f"{esm_user_m['MAD'] - esm_opt_m['MAD']:+,.0f} vs optimal",
        delta_color="inverse",
        help="Mean Absolute Deviation—average absolute monthly forecast error measured in vehicle units.",
    )
    m4.metric(
        "RMSE (Units)",
        f"{esm_user_m['RMSE']:,.0f}",
        delta=f"{esm_user_m['RMSE'] - esm_opt_m['RMSE']:+,.0f} vs optimal",
        delta_color="inverse",
        help="Root Mean Squared Error—penalizes large single-month misses more heavily than MAD.",
    )
    m5.metric(
        "MFE (Bias, Units)",
        f"{esm_user_m['MFE']:+,.0f}",
        delta="Mean Forecast Error (Actual - Fcst)",
        delta_color="off",
        help="Average signed forecast error; near zero means unbiased, positive means under-forecasting, negative means over-forecasting.",
    )

    sma_fit, sma_next, sma_m = base["sma"]
    wma_fit, wma_next, wma_m = base["wma"]
    esm50_fit, esm50_next, esm50_m = base["esm50"]
    reg_int, reg_slope, reg_fit, reg_horizon, reg_m = base["reg"]

    interactive_esm_label = f"ESM (Interactive alpha={user_alpha:.2f})"
    holt_label = f"Holt Trend (a={h_a:.2f}, b={h_b:.2f})"

    model_rows = [
        {
            "Model": "SMA (3-Month)",
            "Apr 2026 Forecast": round(sma_next, 1),
            "MAPE (%)": round(sma_m["MAPE_pct"], 2),
            "MAD (Units)": round(sma_m["MAD"], 1),
            "RMSE (Units)": round(sma_m["RMSE"], 1),
            "MFE (Units)": round(sma_m["MFE"], 1),
            "Eval Months": sma_m["n_eval"],
        },
        {
            "Model": "WMA (0.5/0.3/0.2)",
            "Apr 2026 Forecast": round(wma_next, 1),
            "MAPE (%)": round(wma_m["MAPE_pct"], 2),
            "MAD (Units)": round(wma_m["MAD"], 1),
            "RMSE (Units)": round(wma_m["RMSE"], 1),
            "MFE (Units)": round(wma_m["MFE"], 1),
            "Eval Months": wma_m["n_eval"],
        },
        {
            "Model": "ESM (alpha=0.50)",
            "Apr 2026 Forecast": round(esm50_next, 1),
            "MAPE (%)": round(esm50_m["MAPE_pct"], 2),
            "MAD (Units)": round(esm50_m["MAD"], 1),
            "RMSE (Units)": round(esm50_m["RMSE"], 1),
            "MFE (Units)": round(esm50_m["MFE"], 1),
            "Eval Months": esm50_m["n_eval"],
        },
        {
            "Model": interactive_esm_label,
            "Apr 2026 Forecast": round(esm_user_next, 1),
            "MAPE (%)": round(esm_user_m["MAPE_pct"], 2),
            "MAD (Units)": round(esm_user_m["MAD"], 1),
            "RMSE (Units)": round(esm_user_m["RMSE"], 1),
            "MFE (Units)": round(esm_user_m["MFE"], 1),
            "Eval Months": esm_user_m["n_eval"],
        },
        {
            "Model": holt_label,
            "Apr 2026 Forecast": round(holt_horizon[0], 1),
            "MAPE (%)": round(holt_m["MAPE_pct"], 2),
            "MAD (Units)": round(holt_m["MAD"], 1),
            "RMSE (Units)": round(holt_m["RMSE"], 1),
            "MFE (Units)": round(holt_m["MFE"], 1),
            "Eval Months": holt_m["n_eval"],
        },
        {
            "Model": "Linear Regression",
            "Apr 2026 Forecast": round(reg_horizon[0], 1),
            "MAPE (%)": round(reg_m["MAPE_pct"], 2),
            "MAD (Units)": round(reg_m["MAD"], 1),
            "RMSE (Units)": round(reg_m["RMSE"], 1),
            "MFE (Units)": round(reg_m["MFE"], 1),
            "Eval Months": reg_m["n_eval"],
        },
    ]

    df_models = pd.DataFrame(model_rows).sort_values("MAPE (%)", ascending=True).reset_index(drop=True)

    col_tbl, col_bar = st.columns([1.15, 1.0])
    with col_tbl:
        st.markdown("#### 6-Model Forecasting Benchmark")
        st.dataframe(
            df_models.style.format(
                {
                    "Apr 2026 Forecast": "{:,.1f}",
                    "MAPE (%)": "{:.2f}%",
                    "MAD (Units)": "{:,.1f}",
                    "RMSE (Units)": "{:,.1f}",
                    "MFE (Units)": "{:+,.1f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )
        st.caption(f"Linear Trend OLS Equation: `Y = {reg_int:,.2f} + {reg_slope:,.2f} · t` (t = 1..24)")

    with col_bar:
        st.markdown("#### Accuracy Comparison (MAPE %)")
        bar_colors = [
            PALETTE["teal"] if m == interactive_esm_label else PALETTE["blue"] if idx == 0 else PALETTE["slate"]
            for idx, m in enumerate(df_models["Model"])
        ]
        fig_mape = go.Figure(
            go.Bar(
                x=df_models["MAPE (%)"],
                y=df_models["Model"],
                orientation="h",
                marker_color=bar_colors,
                text=[f"{v:.2f}%" for v in df_models["MAPE (%)"]],
                textposition="outside",
                hovertemplate="%{y}<br>MAPE: %{x:.2f}%<extra></extra>",
            )
        )
        fig_mape.update_layout(
            title="Model MAPE (%) — Lower is Better",
            xaxis_title="MAPE (%)",
            yaxis=dict(autorange="reversed"),
            xaxis_range=[0, max(df_models["MAPE (%)"]) * 1.18],
        )
        apply_plotly_theme(fig_mape, height=340)
        st.plotly_chart(fig_mape, use_container_width=True)

    # Time-series chart: Actual vs. Selected Model Forecasts
    st.markdown("#### Actual Monthly Dispatches vs. Selected Model Forecasts (Apr 2024 – Mar 2026 + Apr 2026)")
    series_map = {
        interactive_esm_label: (esm_user_fit, esm_user_next, PALETTE["teal"], "solid"),
        "ESM (alpha=0.50)": (esm50_fit, esm50_next, PALETTE["cyan"], "dot"),
        holt_label: (holt_fit, holt_horizon[0], PALETTE["amber"], "dash"),
        "Linear Regression": (reg_fit, reg_horizon[0], PALETTE["purple"], "dashdot"),
        "WMA (0.5/0.3/0.2)": (wma_fit, wma_next, PALETTE["emerald"], "dot"),
        "SMA (3-Month)": (sma_fit, sma_next, PALETTE["slate"], "dot"),
    }

    selected_models = st.multiselect(
        "Select forecasting models to overlay on Actual Dispatches:",
        options=list(series_map.keys()),
        default=[interactive_esm_label, holt_label, "Linear Regression"],
    )

    x_labels = months + ["2026-04 (Fcst)"]
    fig_ts = go.Figure()
    fig_ts.add_trace(
        go.Scatter(
            x=months,
            y=sales,
            mode="lines+markers",
            name="Actual Sales (Units)",
            line=dict(color=PALETTE["blue"], width=3),
            marker=dict(size=6),
            hovertemplate="%{x}: %{y:,.0f} units<extra>Actual</extra>",
        )
    )

    for m_name in selected_models:
        fitted_vals, next_val, color, dash_style = series_map[m_name]
        y_vals = list(fitted_vals) + [next_val]
        fig_ts.add_trace(
            go.Scatter(
                x=x_labels,
                y=y_vals,
                mode="lines+markers",
                name=m_name,
                line=dict(color=color, width=2.2, dash=dash_style),
                marker=dict(size=5),
                hovertemplate="%{x}: %{y:,.0f} units<extra>" + m_name + "</extra>",
            )
        )

    fig_ts.update_layout(
        title="Maruti Suzuki Monthly Sales & Model Fit (Apr 2024 – Apr 2026)",
        xaxis_title="Month",
        yaxis_title="Vehicles (Units)",
        hovermode="x unified",
    )
    apply_plotly_theme(fig_ts, height=430)
    st.plotly_chart(fig_ts, use_container_width=True)


# ===========================================================================
# TAB 2 — PRODUCTION LP & SHADOW-PRICE SIMULATOR
# ===========================================================================
with tab2:
    st.subheader("Multi-Period Aggregate Production & Inventory LP (Q1 FY2026–27)")
    st.caption(
        "What this view shows: Solves the optimal 3-month mix of regular shifts, overtime, and pre-built inventory, and prices every capacity bottleneck via dual shadow prices."
    )
    st.write(
        "Exact Big-M Simplex LP maximizing 3-month net contribution: "
        "`Max Σ (65,000·S_t − 12,000·O_t − 5,000·I_t)` subject to `S_t ≤ D_t`, "
        "`Storage ≤ 30,000`, `Initial Inv = 5,000`, and `Ending Safety Stock ≥ 5,000`."
    )

    s1, s2, s3, s4 = st.columns(4)
    reg_cap = s1.slider(
        "Regular Capacity (units/mo)",
        min_value=180_000,
        max_value=240_000,
        value=210_000,
        step=2_500,
    )
    ot_cap = s2.slider(
        "Overtime Cap (units/mo)",
        min_value=0,
        max_value=50_000,
        value=25_000,
        step=2_500,
    )
    holding_cost = s3.slider(
        "Holding Cost (₹/unit/mo)",
        min_value=1_000,
        max_value=15_000,
        value=5_000,
        step=500,
    )
    demand_shock_pct = s4.slider(
        "Demand Shock (%)",
        min_value=-15,
        max_value=15,
        value=0,
        step=1,
    )

    shocked_demands = [round(v * (1.0 + demand_shock_pct / 100.0), 0) for v in base_q1_demands]

    try:
        lp_res = solve_aggregate_production_lp(
            demands=shocked_demands,
            reg_cap=float(reg_cap),
            ot_cap=float(ot_cap),
            holding_cost=float(holding_cost),
        )
    except ValueError as exc:
        st.error(
            f"**Infeasible LP Configuration:** `{exc}`. "
            "Check that combined capacity and initial inventory (`5,000` units) can satisfy "
            "mandatory ending safety stock (`5,000` units) within yard storage limits (`30,000` units)."
        )
    else:
        sched = lp_res["schedule"]
        tot_sold = sum(r["units_sold"] for r in sched)
        tot_demand = sum(r["demand"] for r in sched)
        tot_ot = sum(r["overtime_prod"] for r in sched)
        tot_unmet = sum(r["unmet_demand"] for r in sched)
        max_ot_total = 3 * ot_cap

        if tot_unmet > 0.5:
            st.warning(
                f"Capacity bottleneck detected: **{tot_unmet:,.0f} units** of Q1 demand go unmet "
                f"under Regular Cap = {reg_cap:,}/mo and Overtime Cap = {ot_cap:,}/mo."
            )

        lp_k1, lp_k2, lp_k3, lp_k4 = st.columns(4)
        lp_k1.metric(
            "3-Month Net Contribution",
            f"₹{lp_res['objective_inr_crore']:,.2f} Cr",
            delta=f"{lp_res['objective_inr_crore'] - base_lp['objective_inr_crore']:+,.2f} Cr vs base",
            help="Total 3-month gross margin minus overtime premiums and inventory holding costs maximized by the LP solver.",
        )
        lp_k2.metric(
            "Total Units Sold",
            f"{tot_sold:,.0f}",
            delta=f"{(tot_sold / tot_demand * 100):.1f}% of {tot_demand:,.0f} demand",
            delta_color="off",
            help="Total Q1 vehicles fulfilled from regular production, overtime, and pre-built inventory.",
        )
        lp_k3.metric(
            "Total Overtime",
            f"{tot_ot:,.0f}",
            delta=f"{(tot_ot / max_ot_total * 100):.1f}% of {max_ot_total:,} cap" if max_ot_total > 0 else "0% (OT disabled)",
            delta_color="off",
            help="Vehicles produced during overtime shifts; LP prefers cheaper pre-building before using overtime.",
        )
        lp_k4.metric(
            "Total Unmet Demand",
            f"{tot_unmet:,.0f}",
            delta="0 stockouts" if tot_unmet < 0.5 else "Lost margin ₹65,000/unit",
            delta_color="normal" if tot_unmet < 0.5 else "inverse",
            help="Forecasted demand that could not be met under the active plant capacity constraints.",
        )

        df_sched = pd.DataFrame(
            [
                {
                    "Month": r["month"],
                    "Demand": r["demand"],
                    "Regular Prod": r["regular_prod"],
                    "Overtime Prod": r["overtime_prod"],
                    "Ending Inventory": r["ending_inventory"],
                    "Units Sold": r["units_sold"],
                    "Unmet Demand": r["unmet_demand"],
                }
                for r in sched
            ]
        )

        c_lp_chart, c_lp_tbl = st.columns([1.15, 1.0])
        with c_lp_chart:
            st.markdown("#### 3-Month Optimal Production & Inventory Schedule")
            fig_lp = go.Figure()
            fig_lp.add_trace(
                go.Bar(
                    x=df_sched["Month"],
                    y=df_sched["Regular Prod"],
                    name="Regular Prod",
                    marker_color=PALETTE["blue"],
                )
            )
            fig_lp.add_trace(
                go.Bar(
                    x=df_sched["Month"],
                    y=df_sched["Overtime Prod"],
                    name="Overtime Prod",
                    marker_color=PALETTE["amber"],
                )
            )
            fig_lp.add_trace(
                go.Bar(
                    x=df_sched["Month"],
                    y=df_sched["Ending Inventory"],
                    name="Ending Inventory",
                    marker_color=PALETTE["teal"],
                )
            )
            fig_lp.add_trace(
                go.Scatter(
                    x=df_sched["Month"],
                    y=df_sched["Demand"],
                    name="Forecast Demand",
                    mode="lines+markers",
                    line=dict(color=PALETTE["red"], width=2.5, dash="dash"),
                    marker=dict(size=8),
                )
            )
            fig_lp.update_layout(
                barmode="stack",
                title="Production Mix, Ending Inventory & Demand Target",
                yaxis_title="Vehicles (Units)",
            )
            apply_plotly_theme(fig_lp, height=380)
            st.plotly_chart(fig_lp, use_container_width=True)

        with c_lp_tbl:
            st.markdown("#### Q1 FY2026–27 Production Schedule Table")
            st.dataframe(
                df_sched.style.format(
                    {
                        "Demand": "{:,.0f}",
                        "Regular Prod": "{:,.0f}",
                        "Overtime Prod": "{:,.0f}",
                        "Ending Inventory": "{:,.0f}",
                        "Units Sold": "{:,.0f}",
                        "Unmet Demand": "{:,.0f}",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )
            st.caption(
                "Base scenario (default sliders): Month 2 pre-builds `4,018` units into inventory "
                "because Month 3 demand (`234,018`) + safety stock (`5,000`) exceeds Month 3 max capacity (`235,000`)."
            )

        # Shadow Prices Section
        st.markdown("#### Dual Shadow Prices (₹/unit Marginal Value of Relaxing Constraints)")
        sp_map: Dict[str, float] = lp_res["shadow_prices_inr_per_unit"]
        df_sp = pd.DataFrame(
            [
                {
                    "Constraint": k,
                    "Shadow Price (₹/unit)": v,
                    "Status": "Binding Bottleneck" if abs(v) > 1e-2 else "Slack / Non-Binding",
                }
                for k, v in sp_map.items()
            ]
        )

        c_sp_chart, c_sp_tbl = st.columns([1.15, 1.0])
        with c_sp_chart:
            sp_colors = [PALETTE["red"] if abs(v) > 1e-2 else PALETTE["slate"] for v in df_sp["Shadow Price (₹/unit)"]]
            fig_sp = go.Figure(
                go.Bar(
                    x=df_sp["Shadow Price (₹/unit)"],
                    y=df_sp["Constraint"],
                    orientation="h",
                    marker_color=sp_colors,
                    text=[f"₹{v:,.0f}" for v in df_sp["Shadow Price (₹/unit)"]],
                    textposition="outside",
                    hovertemplate="%{y}: ₹%{x:,.2f}/unit<extra></extra>",
                )
            )
            max_sp = max(df_sp["Shadow Price (₹/unit)"].max(), 1_000.0)
            fig_sp.update_layout(
                title="Constraint Shadow Prices (₹/unit)",
                xaxis_title="Marginal Contribution Impact (₹/unit)",
                yaxis=dict(autorange="reversed"),
                xaxis_range=[0, max_sp * 1.22],
            )
            apply_plotly_theme(fig_sp, height=430)
            st.plotly_chart(fig_sp, use_container_width=True)

        with c_sp_tbl:
            st.dataframe(
                df_sp.style.format({"Shadow Price (₹/unit)": "₹{:,.2f}"}),
                use_container_width=True,
                hide_index=True,
                height=430,
            )


# ===========================================================================
# TAB 3 — EOQ TRADE-OFF CALCULATOR
# ===========================================================================
with tab3:
    st.subheader("Economic Order Quantity (EOQ) & Relevant Cost Trade-Off")
    st.caption(
        "What this view shows: Finds the exact batch size (Q*) where annual ordering costs and warehouse holding costs meet at the lowest total annual cost."
    )
    st.write(
        "Closed-form batch sizing `Q* = √(2·D·S / H)` balancing annual setup/ordering costs "
        "`(D/Q)·S` against annual holding costs `(Q/2)·H`."
    )

    e_col1, e_col2, e_col3 = st.columns(3)
    s_val = e_col1.slider(
        "Ordering Cost S (₹/order)",
        min_value=25_000,
        max_value=500_000,
        value=150_000,
        step=5_000,
    )
    h_val = e_col2.slider(
        "Holding Cost H (₹/unit/yr)",
        min_value=1_000,
        max_value=15_000,
        value=5_000,
        step=250,
    )
    d_val = e_col3.number_input(
        "Annual Demand D (units/yr)",
        min_value=500_000,
        max_value=5_000_000,
        value=2_677_272,
        step=50_000,
        help="Default 2,677,272 = 12 × 223,106 (annualized Apr 2026 ESM forecast).",
    )

    eoq_res = compute_eoq(
        annual_demand=float(d_val),
        ordering_cost=float(s_val),
        holding_cost_per_unit_yr=float(h_val),
    )

    q_star = eoq_res["eoq_units"]
    trc_inr = eoq_res["total_relevant_cost_inr"]
    trc_cr = trc_inr / 1e7

    ek1, ek2, ek3, ek4 = st.columns(4)
    ek1.metric(
        "Q* (EOQ Units)",
        f"{q_star:,.0f} units",
        delta=f"Exact: {q_star:,.2f}",
        delta_color="off",
        help="Optimal order batch size that balances annual ordering cost against inventory holding cost.",
    )
    ek2.metric(
        "Orders / Year",
        f"{eoq_res['orders_per_year']:,.1f}",
        help="Number of replenishment orders placed annually (Annual Demand ÷ Q*).",
    )
    ek3.metric(
        "Cycle Time (Days)",
        f"{eoq_res['days_between_orders']:.2f} days",
        help="Average calendar days between consecutive replenishment orders (365 ÷ Orders/Year).",
    )
    ek4.metric(
        "Min Total Relevant Cost",
        f"₹{trc_cr:,.2f} Cr",
        delta=f"₹{trc_inr:,.0f} / yr",
        delta_color="off",
        help="Minimum combined annual ordering + holding cost achieved at the optimal order quantity Q*.",
    )

    # Build smooth cost curve around Q* (0.35x to 2.25x)
    multipliers = [0.35 + i * (1.90 / 60) for i in range(61)]
    q_grid = [q_star * m for m in multipliers]
    oc_grid = [(float(d_val) / q) * float(s_val) / 1e7 for q in q_grid]
    hc_grid = [(q / 2.0) * float(h_val) / 1e7 for q in q_grid]
    tc_grid = [oc + hc for oc, hc in zip(oc_grid, hc_grid)]

    fig_eoq = go.Figure()
    fig_eoq.add_trace(
        go.Scatter(
            x=q_grid,
            y=oc_grid,
            mode="lines",
            name="Annual Ordering Cost (₹ Cr)",
            line=dict(color=PALETTE["amber"], width=2.5, dash="dash"),
            hovertemplate="Q = %{x:,.0f}<br>Ordering: ₹%{y:.2f} Cr<extra></extra>",
        )
    )
    fig_eoq.add_trace(
        go.Scatter(
            x=q_grid,
            y=hc_grid,
            mode="lines",
            name="Annual Holding Cost (₹ Cr)",
            line=dict(color=PALETTE["teal"], width=2.5, dash="dot"),
            hovertemplate="Q = %{x:,.0f}<br>Holding: ₹%{y:.2f} Cr<extra></extra>",
        )
    )
    fig_eoq.add_trace(
        go.Scatter(
            x=q_grid,
            y=tc_grid,
            mode="lines",
            name="Total Relevant Cost (₹ Cr)",
            line=dict(color=PALETTE["blue"], width=3.2),
            hovertemplate="Q = %{x:,.0f}<br>Total: ₹%{y:.2f} Cr<extra></extra>",
        )
    )
    fig_eoq.add_vline(
        x=q_star,
        line_width=2,
        line_dash="dash",
        line_color=PALETTE["red"],
        annotation_text=f"Q* = {q_star:,.0f} units (₹{trc_cr:.2f} Cr)",
        annotation_position="top right",
    )
    fig_eoq.update_layout(
        title="EOQ Cost Trade-Off Curve (Ordering vs. Holding vs. Total Cost)",
        xaxis_title="Order Quantity Q (Units)",
        yaxis_title="Annual Relevant Cost (₹ Crore)",
        hovermode="x unified",
    )
    apply_plotly_theme(fig_eoq, height=430)
    st.plotly_chart(fig_eoq, use_container_width=True)

    st.markdown("#### Order Quantity Sensitivity Schedule (`compute_eoq` multipliers)")
    df_eoq_curve = pd.DataFrame(eoq_res["cost_curve"]).rename(
        columns={
            "multiplier": "Q / Q* Multiplier",
            "order_qty": "Order Qty (Units)",
            "ordering_cost_inr": "Ordering Cost (₹)",
            "holding_cost_inr": "Holding Cost (₹)",
            "total_cost_inr": "Total Cost (₹)",
        }
    )
    st.dataframe(
        df_eoq_curve.style.format(
            {
                "Q / Q* Multiplier": "{:.1f}x",
                "Order Qty (Units)": "{:,.1f}",
                "Ordering Cost (₹)": "₹{:,.0f}",
                "Holding Cost (₹)": "₹{:,.0f}",
                "Total Cost (₹)": "₹{:,.0f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )


# ===========================================================================
# TAB 4 — COMPANION OR SUITE
# ===========================================================================
with tab4:
    st.subheader("Companion Operations Research (OR) Reference Suite")
    st.caption(
        "What this view shows: Interactive Python solvers reproducing 4 classic Operations Research models—Transportation, Max-Profit Allocation, 5-City TSP routing, and Classical EOQ."
    )
    st.write(
        "Interactive solvers from `scripts/or_models_reference.py` reproducing the Excel Solver OR models: "
        "Transportation (Min Cost), Max-Profit Allocation, 5-City Exact TSP, and Classical EOQ Reference."
    )

    or_section = st.radio(
        "Select OR Model Module:",
        options=[
            "1. Transportation (Min Cost)",
            "2. Max-Profit Allocation (Max-Min)",
            "3. 5-City Traveling Salesman (TSP)",
            "4. Classical EOQ Reference",
        ],
        horizontal=True,
    )

    # -----------------------------------------------------------------------
    # 4.1 Transportation (Min Cost)
    # -----------------------------------------------------------------------
    if or_section == "1. Transportation (Min Cost)":
        t_left, t_right = st.columns([2, 1])
        with t_left:
            t_case = st.selectbox(
                "Choose Benchmark Case:",
                [
                    "Balanced Transportation (3×4, Base Min Cost = 904.0)",
                    "Transportation Example 2 (3×4, Base Min Cost = 100.0)",
                ],
            )
        with t_right:
            t_mult = st.slider("Cost Matrix Multiplier", min_value=0.5, max_value=2.0, value=1.0, step=0.1)

        if t_case.startswith("Balanced"):
            base_costs = [[20.0, 30.0, 50.0, 17.0], [70.0, 35.0, 40.0, 60.0], [40.0, 12.0, 60.0, 25.0]]
            base_supply = [7.0, 10.0, 18.0]
            base_demand = [5.0, 8.0, 7.0, 15.0]
            case_key = "bal"
        else:
            base_costs = [[2.0, 3.0, 11.0, 7.0], [1.0, 0.0, 6.0, 1.0], [5.0, 8.0, 15.0, 9.0]]
            base_supply = [6.0, 1.0, 10.0]
            base_demand = [7.0, 5.0, 3.0, 2.0]
            case_key = "ex2"

        scaled_costs = [[round(c * t_mult, 2) for c in row] for row in base_costs]
        df_cost_in = pd.DataFrame(scaled_costs, index=["P1", "P2", "P3"], columns=["D1", "D2", "D3", "D4"])
        df_sup_in = pd.DataFrame({"Supply": base_supply}, index=["P1", "P2", "P3"])
        df_dem_in = pd.DataFrame([base_demand], index=["Demand"], columns=["D1", "D2", "D3", "D4"])

        ed1, ed2 = st.columns([2.2, 1.0])
        with ed1:
            st.markdown("**Unit Shipping Costs (Editable)**")
            edited_cost_df = st.data_editor(df_cost_in, key=f"cost_{case_key}_{t_mult}", use_container_width=True)
        with ed2:
            st.markdown("**Plant Supply (Editable)**")
            edited_sup_df = st.data_editor(df_sup_in, key=f"sup_{case_key}", use_container_width=True)

        st.markdown("**Destination Demand (Editable)**")
        edited_dem_df = st.data_editor(df_dem_in, key=f"dem_{case_key}", use_container_width=True)

        try:
            costs_mat = edited_cost_df.astype(float).values.tolist()
            sup_vec = edited_sup_df["Supply"].astype(float).tolist()
            dem_vec = edited_dem_df.iloc[0].astype(float).tolist()
            if any(v < 0 for v in sup_vec + dem_vec):
                raise ValueError("Supply and Demand must be non-negative.")
            t_res = solve_transportation(costs_mat, supply=sup_vec, demand=dem_vec, maximize=False)
        except Exception as exc:
            st.error(f"Could not solve transportation LP: {exc}")
        else:
            tk1, tk2, tk3 = st.columns(3)
            tk1.metric(
                "Minimum Total Cost",
                f"{t_res['total_value']:,.2f}",
                help="Lowest possible total shipping cost satisfying all plant capacities and destination demands.",
            )
            tk2.metric(
                "Total Supply / Demand",
                f"{sum(sup_vec):,.1f} / {sum(dem_vec):,.1f}",
                help="Aggregate plant supply compared against total destination demand across the network.",
            )
            tk3.metric(
                "Balance Status",
                t_res["dummy_added"] or "Balanced (Exact)",
                help="Shows whether total supply equals total demand or if a dummy row/column was added to balance the LP.",
            )

            alloc = t_res["allocation"]
            row_names = ["P1", "P2", "P3"] + (["Dummy Supply"] if len(alloc) > 3 else [])
            col_names = ["D1", "D2", "D3", "D4"] + (["Dummy Demand"] if len(alloc[0]) > 4 else [])
            df_alloc = pd.DataFrame(alloc, index=row_names, columns=col_names)

            r1, r2 = st.columns(2)
            with r1:
                st.markdown("**Optimal Allocation Matrix**")
                st.dataframe(df_alloc.style.format("{:,.2f}"), use_container_width=True)
            with r2:
                fig_heat = go.Figure(
                    go.Heatmap(
                        z=alloc,
                        x=col_names,
                        y=row_names,
                        colorscale="Blues",
                        text=[[f"{v:,.1f}" for v in row] for row in alloc],
                        texttemplate="%{text}",
                        hovertemplate="%{y} → %{x}: %{z:,.2f} units<extra></extra>",
                    )
                )
                fig_heat.update_layout(title="Shipment Allocation Heatmap", yaxis=dict(autorange="reversed"))
                apply_plotly_theme(fig_heat, height=280)
                st.plotly_chart(fig_heat, use_container_width=True)

    # -----------------------------------------------------------------------
    # 4.2 Max-Profit Allocation
    # -----------------------------------------------------------------------
    elif or_section == "2. Max-Profit Allocation (Max-Min)":
        p_mult = st.slider("Unit Profit Multiplier", min_value=0.5, max_value=2.0, value=1.0, step=0.1)
        base_profit = [[6.0, 6.0, 6.0, 4.0], [4.0, 2.0, 4.0, 5.0], [5.0, 6.0, 7.0, 8.0]]
        scaled_profit = [[round(v * p_mult, 2) for v in row] for row in base_profit]

        df_p_in = pd.DataFrame(scaled_profit, index=["Plant 1", "Plant 2", "Plant 3"], columns=["Mkt 1", "Mkt 2", "Mkt 3", "Mkt 4"])
        df_ps_in = pd.DataFrame({"Supply": [310.0, 100.0, 290.0]}, index=["Plant 1", "Plant 2", "Plant 3"])
        df_pd_in = pd.DataFrame([[150.0, 130.0, 120.0, 300.0]], index=["Demand"], columns=["Mkt 1", "Mkt 2", "Mkt 3", "Mkt 4"])

        pe1, pe2 = st.columns([2.2, 1.0])
        with pe1:
            st.markdown("**Unit Profit Matrix (Editable)**")
            ed_p = st.data_editor(df_p_in, key=f"profit_{p_mult}", use_container_width=True)
        with pe2:
            st.markdown("**Plant Supply (Editable)**")
            ed_ps = st.data_editor(df_ps_in, key="profit_sup", use_container_width=True)

        st.markdown("**Market Demand (Editable)**")
        ed_pd = st.data_editor(df_pd_in, key="profit_dem", use_container_width=True)

        try:
            p_mat = ed_p.astype(float).values.tolist()
            ps_vec = ed_ps["Supply"].astype(float).tolist()
            pd_vec = ed_pd.iloc[0].astype(float).tolist()
            if any(v < 0 for v in ps_vec + pd_vec):
                raise ValueError("Supply and Demand must be non-negative.")
            p_res = solve_transportation(p_mat, supply=ps_vec, demand=pd_vec, maximize=True)
        except Exception as exc:
            st.error(f"Could not solve Max-Profit LP: {exc}")
        else:
            pk1, pk2, pk3 = st.columns(3)
            pk1.metric(
                "Maximum Total Profit",
                f"{p_res['total_value']:,.2f}",
                help="Highest achievable total contribution by routing plant supply to the most profitable markets.",
            )
            pk2.metric(
                "Total Allocated Units",
                f"{min(sum(ps_vec), sum(pd_vec)):,.1f}",
                help="Total units shipped across all plant-to-market lanes in the optimal solution.",
            )
            pk3.metric(
                "Balance Status",
                p_res["dummy_added"] or "Balanced (700 units)",
                help="Indicates whether plant supply and market demand match exactly or required a balancing dummy lane.",
            )

            p_alloc = p_res["allocation"]
            p_rows = ["Plant 1", "Plant 2", "Plant 3"] + (["Dummy Supply"] if len(p_alloc) > 3 else [])
            p_cols = ["Mkt 1", "Mkt 2", "Mkt 3", "Mkt 4"] + (["Dummy Demand"] if len(p_alloc[0]) > 4 else [])
            df_p_alloc = pd.DataFrame(p_alloc, index=p_rows, columns=p_cols)

            pr1, pr2 = st.columns(2)
            with pr1:
                st.markdown("**Optimal Profit-Maximizing Allocation**")
                st.dataframe(df_p_alloc.style.format("{:,.2f}"), use_container_width=True)
            with pr2:
                fig_p_heat = go.Figure(
                    go.Heatmap(
                        z=p_alloc,
                        x=p_cols,
                        y=p_rows,
                        colorscale="Teal",
                        text=[[f"{v:,.0f}" for v in row] for row in p_alloc],
                        texttemplate="%{text}",
                        hovertemplate="%{y} → %{x}: %{z:,.2f} units<extra></extra>",
                    )
                )
                fig_p_heat.update_layout(title="Max-Profit Allocation Heatmap", yaxis=dict(autorange="reversed"))
                apply_plotly_theme(fig_p_heat, height=280)
                st.plotly_chart(fig_p_heat, use_container_width=True)

    # -----------------------------------------------------------------------
    # 4.3 5-City Traveling Salesman Problem
    # -----------------------------------------------------------------------
    elif or_section == "3. 5-City Traveling Salesman (TSP)":
        base_tsp = [
            [0.0, 375.0, 600.0, 150.0, 190.0],
            [375.0, 0.0, 300.0, 350.0, 175.0],
            [600.0, 300.0, 0.0, 350.0, 500.0],
            [160.0, 350.0, 350.0, 0.0, 300.0],
            [190.0, 175.0, 500.0, 300.0, 0.0],
        ]
        city_labels = ["City 1", "City 2", "City 3", "City 4", "City 5"]
        df_tsp_in = pd.DataFrame(base_tsp, index=city_labels, columns=city_labels)

        tsp_c1, tsp_c2 = st.columns([2.0, 1.0])
        with tsp_c1:
            st.markdown("**5-City Distance Matrix (Editable — Asymmetric Supported)**")
            ed_tsp = st.data_editor(df_tsp_in, key="tsp_mat", use_container_width=True)
        with tsp_c2:
            start_city = st.selectbox("Display Tour Starting at City:", [1, 2, 3, 4, 5], index=0)
            st.caption(
                "Note: City 1 → City 4 is `150` while City 4 → City 1 is `160`. "
                "`solve_tsp_exact` evaluates all `(5-1)! = 24` directed tours."
            )

        try:
            tsp_mat = ed_tsp.astype(float).values.tolist()
            tsp_res = solve_tsp_exact(tsp_mat)
        except Exception as exc:
            st.error(f"Could not solve TSP: {exc}")
        else:
            raw_tour: List[int] = tsp_res["optimal_tour_1_indexed"]  # e.g. [1, 4, 3, 2, 5, 1]
            cycle_nodes = raw_tour[:-1]
            idx_start = cycle_nodes.index(start_city)
            rotated_tour = cycle_nodes[idx_start:] + cycle_nodes[:idx_start] + [start_city]

            tk1, tk2 = st.columns(2)
            tk1.metric(
                "Optimal Tour Distance",
                f"{tsp_res['optimal_distance']:,.1f}",
                help="Shortest closed loop visiting every city exactly once and returning to the starting city.",
            )
            tk2.metric(
                "Optimal Directed Tour",
                " → ".join(map(str, rotated_tour)),
                help="Exact sequence of cities yielding the minimum total travel distance (supports asymmetric leg distances).",
            )

            # Build circular pentagon coordinates for Cities 1..5
            coords = {}
            for city in range(1, 6):
                angle = math.pi / 2 - 2 * math.pi * (city - 1) / 5
                coords[city] = (math.cos(angle), math.sin(angle))

            fig_tsp = go.Figure()
            leg_rows = []
            for k in range(len(rotated_tour) - 1):
                u, v = rotated_tour[k], rotated_tour[k + 1]
                d_uv = tsp_mat[u - 1][v - 1]
                leg_rows.append({"Leg": k + 1, "From": f"City {u}", "To": f"City {v}", "Distance": d_uv})
                x0, y0 = coords[u]
                x1, y1 = coords[v]
                fig_tsp.add_trace(
                    go.Scatter(
                        x=[x0, x1],
                        y=[y0, y1],
                        mode="lines",
                        line=dict(color=PALETTE["teal"], width=3),
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )
                fig_tsp.add_annotation(
                    x=(x0 + x1) / 2,
                    y=(y0 + y1) / 2,
                    text=f"{d_uv:.0f}",
                    showarrow=False,
                    font=dict(size=12, color=PALETTE["amber"]),
                    bgcolor="rgba(128,128,128,0.18)",
                )

            fig_tsp.add_trace(
                go.Scatter(
                    x=[coords[c][0] for c in range(1, 6)],
                    y=[coords[c][1] for c in range(1, 6)],
                    mode="markers+text",
                    text=[f"City {c}" + (" (Start)" if c == start_city else "") for c in range(1, 6)],
                    textposition="top center",
                    marker=dict(
                        size=[22 if c == start_city else 16 for c in range(1, 6)],
                        color=[PALETTE["red"] if c == start_city else PALETTE["blue"] for c in range(1, 6)],
                    ),
                    showlegend=False,
                    hoverinfo="text",
                )
            )
            fig_tsp.update_layout(
                title=f"Optimal 5-City TSP Tour (Total = {tsp_res['optimal_distance']:,.0f})",
                xaxis=dict(visible=False, range=[-1.35, 1.35]),
                yaxis=dict(visible=False, range=[-1.35, 1.35], scaleanchor="x", scaleratio=1),
            )
            apply_plotly_theme(fig_tsp, height=380)

            vc1, vc2 = st.columns([1.2, 1.0])
            with vc1:
                st.plotly_chart(fig_tsp, use_container_width=True)
            with vc2:
                st.markdown("**Leg-by-Leg Tour Breakdown**")
                st.dataframe(
                    pd.DataFrame(leg_rows).style.format({"Distance": "{:,.1f}"}),
                    use_container_width=True,
                    hide_index=True,
                )

    # -----------------------------------------------------------------------
    # 4.4 Classical EOQ Reference
    # -----------------------------------------------------------------------
    else:
        st.markdown("#### Classical EOQ Reference (`Descriptive Statistics OPA.xlsx` — EOQ Tab)")
        c1, c2, c3 = st.columns(3)
        d_ref = c1.number_input("Annual Demand (D)", min_value=100.0, max_value=1_000_000.0, value=10_000.0, step=500.0)
        s_ref = c2.number_input("Ordering Cost (S)", min_value=1.0, max_value=10_000.0, value=25.0, step=5.0)
        h_ref = c3.number_input("Holding Cost (H / unit / yr)", min_value=0.05, max_value=100.0, value=0.5, step=0.1)

        ref_eoq = compute_eoq(annual_demand=float(d_ref), ordering_cost=float(s_ref), holding_cost_per_unit_yr=float(h_ref))
        rk1, rk2, rk3, rk4 = st.columns(4)
        rk1.metric(
            "Classical EOQ (Q*)",
            f"{ref_eoq['eoq_units']:,.1f} units",
            help="Optimal order quantity minimizing total annual ordering plus holding cost.",
        )
        rk2.metric(
            "Orders / Year",
            f"{ref_eoq['orders_per_year']:,.2f}",
            help="Expected number of replenishment orders placed per year.",
        )
        rk3.metric(
            "Cycle Time",
            f"{ref_eoq['days_between_orders']:,.2f} days",
            help="Average days between consecutive replenishment orders.",
        )
        rk4.metric(
            "Total Relevant Cost",
            f"{ref_eoq['total_relevant_cost_inr']:,.2f}",
            help="Combined annual ordering and holding cost at Q*.",
        )
