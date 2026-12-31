# Maruti Suzuki Demand Forecasting, Production Optimization (LP) & EOQ Analytics

[![Streamlit App](https://img.shields.io/badge/Streamlit_App-Live_Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://maruti-suzuki-demand-forecasting-optimization.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-Zero--Dependency%20Solvers-3776AB?logo=python&logoColor=white)](scripts/maruti_ops_analytics.py)
[![Notebook](https://img.shields.io/badge/Jupyter-Walkthrough%20Notebook-F37626?logo=jupyter&logoColor=white)](notebooks/maruti_demand_forecasting_or.ipynb)
[![Domain](https://img.shields.io/badge/Domain-Supply%20Chain%20%26%20Operations%20Research-0D9488.svg)](#)

> **Live Interactive App:** [Maruti Suzuki Demand Forecasting & Production LP Suite](https://maruti-suzuki-demand-forecasting-optimization.streamlit.app/)

An end-to-end **Operations Analytics & Supply Chain Optimization** case study for **Maruti Suzuki India Limited**. It benchmarks **6 time-series forecasting models** on **24 months of verified public monthly vehicle dispatches (FY2024–25 & FY2025–26)**, feeds those demand forecasts into a **3-month Aggregate Production & Inventory Linear Program (LP)** with exact **Shadow Price sensitivity analysis**, and pairs the schedule with **Economic Order Quantity (EOQ)** batch sizing and a companion **Operations Research (OR)** solver suite.

| Project Snapshot | Details |
|---|---|
| **Business Domain** | Automotive Supply Chain, Demand Planning & Production Optimization |
| **Data Scope** | 24 monthly wholesale dispatches (`Apr 2024 – Mar 2026`): `2.23M` (FY25) → `2.42M` (FY26, **`+8.43% YoY`**) |
| **Core Tools** | Pure Python 3 (custom Big-M Simplex LP, Forecasting, EOQ, Transportation & TSP solvers), Plotly, Streamlit, Jupyter |
| **Primary Deliverable** | Zero-dependency OR engine, 4 analytical charts, walkthrough notebook, and a 4-tab Streamlit Operations Simulator |
| **Key Business Insight** | Pre-building **`4,018` units** in Month 2 prevents Month 3 stockouts and delivers **`₹4,422.72 Cr`** in 3-month net contribution (`₹17,000/unit` Month-3 bottleneck shadow price) |

---

## 1. Business Context & Problem Statement

Automotive plants operate on tight capacity and working-capital margins: **over-producing** ties up cash and yard space (`₹5,000/unit/month` holding cost), while **under-producing** during demand surges results in missed sales (`₹65,000/unit` contribution margin) or expensive overtime shifts (`₹12,000/unit` premium).

This project answers three practical Operations & Planning decisions:
1. **Demand Forecasting:** Which time-series model minimizes monthly forecast error (MAPE / MAD) across `4.66M` cumulative vehicles?
2. **Production & Inventory Scheduling (LP):** Given regular capacity (`210,000` units/mo), overtime capacity (`25,000` units/mo), and yard storage (`30,000` units), how should Q1 FY2026–27 production and pre-built inventory be scheduled to maximize net profit?
3. **Replenishment Batch Sizing (EOQ):** What order quantity minimizes combined annual setup/ordering and inventory holding costs?

---

## 2. What I Did, How I Did It & Business Impact

- **Audited and upgraded coursework baselines to real-world operations standards:** Replaced a classroom stock-price proxy (`MAPE 7.13%`) with **24 months of official Maruti Suzuki wholesale dispatches** (`data/maruti_suzuki_monthly_sales_fy25_fy26.csv`), and reformulated a flawed single-period LP (which rewarded *produced* units rather than *sold* units) into a **3-month sales-constrained LP (`S_t ≤ D_t`)**.
- **Benchmarked 6 forecasting models to minimize dispatch error:** Implemented SMA, WMA, Exponential Smoothing (ESM), Holt's Trend, and Linear Regression in zero-dependency Python (`scripts/maruti_ops_analytics.py`), identifying **Optimal ESM ($\alpha = 0.55$)** as the lowest-error model (**`5.78%` MAPE**, **`11,586` MAD**, Apr 2026 forecast = **`223,106` units**).
- **Solved multi-period production planning & bottleneck economics:** Built an exact Big-M Simplex LP solver maximizing Q1 FY2026–27 net contribution at **`₹4,422.72 Cr`** (`692,685` units fulfilled, **0 stockouts**). The LP automatically pre-builds **`4,018` units in Month 2** to cover Month 3's capacity shortfall and quantifies exact **Shadow Prices** (`₹17,000/unit` for Month 3 regular capacity vs. `₹12,000/unit` in Months 1–2).
- **Optimized component batch sizing & companion OR models:** Computed **EOQ = `12,674` units** (`211.2` orders/yr, every `1.73` days, minimum relevant cost **`₹6.34 Cr/yr`**) and reproduced 5 classic OR models (Transportation, Max-Profit Allocation, 5-City TSP, Classical EOQ) in `scripts/or_models_reference.py`.
- **Built an interactive management simulator:** Created a 4-tab Streamlit dashboard (`streamlit_app.py`) where planners can tune ESM $\alpha$, stress-test demand shocks (`±15%`), adjust plant capacity, and inspect live shadow prices and EOQ cost curves.

---

## 3. End-to-End Analytical Workflow

```mermaid
flowchart LR
    A["1. Official Sales Data<br/>24 Months (FY25–FY26)<br/>4.66M Cumulative Units"] --> B["2. 6-Model Forecasting<br/>SMA, WMA, ESM, Holt, OLS<br/>Best: ESM α=0.55 (5.78% MAPE)"]
    B --> C["3. 3-Month Production LP<br/>Big-M Simplex Solver<br/>Z* = ₹4,422.72 Cr | 0 Stockouts"]
    C --> D["4. Shadow Price & EOQ<br/>M3 Bottleneck = ₹17,000/u<br/>EOQ = 12,674 Units"]
    D --> E["5. Executive Delivery<br/>4 Charts + Notebook +<br/>4-Tab Streamlit Simulator"]
```

1. **Data Collection:** Compiled 24 monthly wholesale dispatches (`Domestic PV + LCV + OEM + Exports`) from official Maruti Suzuki press releases (`Apr 2024 – Mar 2026`).
2. **Forecasting Competition:** Evaluated 6 quantitative methods on MAPE, MAD, RMSE, and MFE bias; selected optimal ESM ($\alpha = 0.55$) for 1-step accuracy and Holt's Trend for the 3-month Q1 demand horizon.
3. **Aggregate Production LP:** Solved the 3-month constrained optimization (`Max Σ (65,000·S_t − 12,000·O_t − 5,000·I_t)`) enforcing regular capacity, overtime caps, yard storage limits, and ending safety stock (`≥ 5,000` units).
4. **Duality & Inventory Optimization:** Extracted dual shadow prices to price capacity bottlenecks and ran closed-form EOQ sensitivity curves.
5. **Interactive Delivery:** Deployed the 4-tab Streamlit Operations Simulator alongside [notebooks/maruti_demand_forecasting_or.ipynb](notebooks/maruti_demand_forecasting_or.ipynb).

---

## 4. Key Concepts Explained Simply

- **MAPE (Mean Absolute Percentage Error):** Measures average forecast error as a percentage of actual sales—`5.78%` MAPE means our monthly forecasts are ~94.2% accurate on average.
- **Exponential Smoothing (ESM, $\alpha$):** A forecasting method that gives higher weight to recent months (`α`) while smoothly fading older months—ideal for tracking shifting automotive demand.
- **Linear Programming (LP) & Simplex:** A mathematical optimization method that finds the single highest-profit production and inventory schedule without violating plant capacity or storage limits.
- **Shadow Price (Dual Value):** Tells management the exact extra profit (in ₹) earned if you expand a tight bottleneck by `+1` unit—showing Month 3 capacity (`₹17,000/unit`) is worth more than Month 1–2 (`₹12,000/unit`).
- **Pre-Building Inventory:** Producing vehicles a month early during spare capacity (`₹5,000` storage cost) to avoid losing a `₹65,000` sale during a peak-demand month.
- **Economic Order Quantity (EOQ):** The sweet-spot replenishment batch size where annual ordering/setup costs and annual warehouse holding costs balance at the lowest total spend.

---

## 5. Verified Results Summary

### A. Time-Series Forecasting Benchmark (`Apr 2024 – Mar 2026`)

| Model | Apr 2026 Forecast | MAD (Units) | RMSE (Units) | MAPE (%) |
|---|---:|---:|---:|---:|
| **ESM (Optimal $\alpha = 0.55$)** *(Best)* | **223,106** | **11,586** | **14,911** | **5.78%** |
| ESM ($\alpha = 0.50$) | 222,853 | 11,743 | 15,104 | 5.85% |
| Linear Regression (`Y = 168,617 + 2,034·t`) | 219,465 | 11,656 | 14,744 | 5.98% |
| WMA (`0.5 / 0.3 / 0.2`) | 224,217 | 12,272 | 15,452 | 6.11% |
| Holt Trend ($\alpha = 0.90, \beta = 0.10$) | 227,772 | 12,252 | 15,469 | 6.16% |
| SMA (3-Month) | 225,403 | 12,955 | 16,239 | 6.45% |

### B. Multi-Period Production LP & EOQ Highlights
- **3-Month Optimal Net Contribution:** **`₹4,422.72 Cr`** (`692,685` units sold; **0 stockouts**).
- **Pre-Build Decision:** Pre-builds `4,018` units in Month 2 because Month 3 demand (`234,018`) + ending safety stock (`5,000`) exceeds Month 3 combined regular + overtime ceiling (`235,000`).
- **EOQ Batch Sizing:** Annualized demand `2,677,272` units/yr (`S = ₹1,50,000`, `H = ₹5,000/unit/yr`) → **$Q^* = 12,674$ units** (`211.2` orders/yr, every `1.73` days, minimum relevant cost **`₹6.34 Cr/yr`**).
- **Companion OR Suite (`scripts/or_models_reference.py`):** Balanced Transportation (`904.0`), Transportation Ex. 2 (`100.0`), Max-Profit Allocation (`4,590.0`), 5-City TSP (`1 → 4 → 3 → 2 → 5 → 1`, distance `1,165`), Classical EOQ (`1,000.0` units).

---

## 6. Visual Highlights

| Forecasting Models Comparison | Forecast Error Metrics (MAPE %) |
|---|---|
| ![Forecasting Models Comparison](assets/01_forecasting_models_comparison.png) | ![Forecasting Error Metrics MAPE](assets/02_forecast_error_metrics_mape.png) |
| *Tracks 24 months of verified dispatches against all 6 forecasting models through Apr 2026.* | *Optimal ESM (`α = 0.55`) achieves the lowest monthly error at `5.78%` MAPE.* |

| Production LP & Shadow Prices | EOQ Cost Trade-Off Curve |
|---|---|
| ![Optimal Production LP and Shadow Prices](assets/03_production_lp_and_sensitivity.png) | ![EOQ Cost Trade-Off Curve](assets/04_eoq_cost_tradeoff_curve.png) |
| *Shows Month 2 pre-building (`4,018` units) and Month 3's `₹17,000/unit` regular-capacity shadow price.* | *Visualizes how ordering and holding costs balance at `Q* = 12,674` units (`₹6.34 Cr/yr`).* |

---

## 7. Repository Structure & Quick Start

```text
Maruti-Suzuki-Demand-Forecasting-Optimization/
├── assets/                                  # 4 verified analytical charts
│   ├── 01_forecasting_models_comparison.png
│   ├── 02_forecast_error_metrics_mape.png
│   ├── 03_production_lp_and_sensitivity.png
│   └── 04_eoq_cost_tradeoff_curve.png
├── data/
│   └── maruti_suzuki_monthly_sales_fy25_fy26.csv
├── docs/
│   ├── methodology_and_results.md
│   ├── model_results.json
│   └── gemini_notebook_upload_pack.md
├── notebooks/
│   └── maruti_demand_forecasting_or.ipynb   # Walkthrough Jupyter notebook
├── scripts/
│   ├── maruti_ops_analytics.py              # Zero-dependency Forecasting, Simplex LP & EOQ
│   └── or_models_reference.py               # Transportation, Allocation & TSP reference suite
├── streamlit_app.py                         # 4-tab interactive Operations Simulator
├── requirements.txt
├── .gitattributes
├── .gitignore
└── README.md
```

### Quick Start
```bash
# Run zero-dependency Python solvers directly
python scripts/maruti_ops_analytics.py
python scripts/or_models_reference.py

# Launch the interactive 4-tab Streamlit simulator
pip install -r requirements.txt
streamlit run streamlit_app.py
```

---

## 8. Role Attribution & Limitations

- **Role:** **Group Leader / Scrum Master & Lead Operations Analyst** (MBA Operations Analytics — independently upgraded with official public dispatch data, multi-period LP reformulation, exact shadow-price duality, and zero-dependency Python solvers).
- **Limitations:** Unit cost parameters (`₹65,000` margin, `₹12,000` overtime premium, `₹5,000` holding cost, `210k` regular capacity) are industry-anchored operational assumptions rather than confidential plant ERP data. Extending to vehicle-segment mix (SUVs vs. Hatchbacks) and seasonal SARIMA/Prophet is a natural next step.
