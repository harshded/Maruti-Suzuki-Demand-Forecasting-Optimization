# Maruti Suzuki Demand Forecasting, Production Optimization (LP) & EOQ Analytics

[![Streamlit App](https://img.shields.io/badge/Streamlit_App-Live_Dashboard_-FF4B4B?logo=streamlit&logoColor=white)](https://maruti-suzuki-demand-forecasting-optimization.streamlit.app/)

> **Live Interactive App (Streamlit Community Cloud):** [`https://maruti-suzuki-demand-forecasting-optimization.streamlit.app/`](https://maruti-suzuki-demand-forecasting-optimization.streamlit.app/) 

> **End-to-End Operations Analytics & Supply Chain Optimization Case Study** — Benchmarking 6 time-series forecasting models on **24 months of verified public Maruti Suzuki vehicle sales (FY2024–25 & FY2025–26)**, feeding forecasts into a **multi-period Aggregate Production & Inventory Linear Program (LP)** with exact **Shadow Price sensitivity analysis**, paired with **EOQ batch sizing** and a companion **Operations Research (OR) solver suite**.

---

## Executive Impact & Contribution Highlights

- **Benchmarked** 6 quantitative demand-forecasting models on 24 months of verified official Maruti Suzuki sales (`Apr 2024 – Mar 2026`; `2.23M → 2.42M` units, `+8.43% YoY`), identifying Exponential Smoothing ($lpha = 0.55$) as the lowest-error model (**5.78% MAPE**).
- **Formulated & Solved** a 3-month Aggregate Production Simplex Linear Program (`Z* = ₹4,422.72 Cr`) with exact shadow prices (`₹17,000` Month-3 bottleneck vs. `₹12,000` M1/M2) and an Economic Order Quantity model (**EOQ = 12,674 units**) to balance capacity and inventory holding costs.
- **Delivered** a zero-dependency Python engine, an interactive **Streamlit Ops Analytics App**, and a client-ready walkthrough notebook ([maruti_demand_forecasting_or.ipynb](notebooks/maruti_demand_forecasting_or.ipynb)).

---

## 1. Overview & Business Problem

Automotive manufacturers operate on tight plant utilization margins: **over-producing** ties up working capital and yard space (`₹5,000/unit/month` holding cost), while **under-producing** during festive or Q4 surges causes missed vehicle sales (`₹65,000/unit` contribution margin) or expensive overtime shifts (`₹12,000/unit` premium).

This project answers three core Operations / Business Analyst decisions for **Maruti Suzuki India Limited**:
1. **Demand Forecasting:** Which forecasting model minimizes monthly dispatch error (MAPE / MAD) across FY2024–25 and FY2025–26 (`4.66M` cumulative vehicles)?
2. **Production & Inventory Optimization (LP):** Given finite regular capacity (`210,000` units/month), overtime capacity (`25,000` units/month), and yard storage (`30,000` units), how should Q1 FY2026–27 production and pre-built inventory be scheduled to maximize net contribution?
3. **Component Inventory Sizing (EOQ):** What replenishment batch size minimizes combined ordering and holding costs?

> **Critical Methodological Upgrade (Academic → Production-Grade):**  
> The original MBA coursework baseline used BSE closing stock price as a demand proxy (`MAPE 7.13%`) and a single-period LP (`Max Z = 50,000X − 5,000I`) that awarded margin to *produced* rather than *sold* units. For this portfolio release, both flaws were explicitly audited and fixed: the model now runs on **official Maruti Suzuki monthly wholesale dispatches** and solves a **3-month sales-revenue LP (`S_t ≤ D_t`)** with exact Simplex dual/shadow-price sensitivity analysis.

---

## 2. Scope & Data Summary

- **Dataset:** [`data/maruti_suzuki_monthly_sales_fy25_fy26.csv`](data/maruti_suzuki_monthly_sales_fy25_fy26.csv) — 24 monthly observations (`Apr 2024 – Mar 2026`) compiled from official Maruti Suzuki India Ltd. monthly sales press releases (Domestic PV + LCV + OEM + Exports).
  - **FY 2024–25 Total:** `2,234,266` units
  - **FY 2025–26 Total:** `2,422,713` units (**`+8.43% YoY`**)
- **Tools & Stack:** Zero-dependency Python 3 (`scripts/maruti_ops_analytics.py`, `scripts/or_models_reference.py`) implementing forecasting, exact Big-M Simplex LP, shadow-price duality, EOQ, Transportation, and TSP models — originally prototyped in Excel Solver.

---

## 3. Methodology & Verified Results

### A. Time-Series Forecasting Benchmark (`Apr 2024 – Mar 2026`)

| Model | Apr 2026 Forecast | MAD (Units) | RMSE (Units) | MAPE (%) |
|---|---:|---:|---:|---:|
| **ESM (Optimal $\alpha = 0.55$)** *(Best)* | **223,106** | **11,586** | **14,911** | **5.78%** |
| ESM ($\alpha = 0.50$) | 222,853 | 11,743 | 15,104 | 5.85% |
| Linear Regression (`Y = 168,617 + 2,034·t`) | 219,465 | 11,656 | 14,744 | 5.98% |
| WMA (`0.5 / 0.3 / 0.2`) | 224,217 | 12,272 | 15,452 | 6.11% |
| Holt Trend ($\alpha = 0.90, \beta = 0.10$) | 227,772 | 12,252 | 15,469 | 6.16% |
| SMA (3-Month) | 225,403 | 12,955 | 16,239 | 6.45% |

![Forecasting Models Comparison](assets/01_forecasting_models_comparison.png)

![Forecasting Error Metrics MAPE](assets/02_forecast_error_metrics_mape.png)

### B. Fixed Multi-Period Aggregate Production & Inventory LP (Q1 FY2026–27)

$$\max Z = \sum_{t=1}^{3} \left( 65{,}000\,S_t - 12{,}000\,O_t - 5{,}000\,I_t \right), \quad S_t \le D_t$$

- **Optimal 3-Month Net Contribution:** **`₹4,422.72 Cr`** (`692,685` units fulfilled; **0 stockouts**)
- **Strategic Pre-Build Insight:** Because Month 3 demand (`234,018`) + required ending safety stock (`5,000`) exceeds Month 3's combined regular + overtime ceiling (`235,000`) by `4,018` units, the LP automatically **pre-builds `4,018` units in Month 2** (`₹5,000` holding) rather than losing `₹65,000/unit` of Month 3 sales.
- **Shadow Price (Bottleneck Economics):** Adding `+1` unit of **Month 3 Regular Capacity** is worth **`₹17,000`** (`₹12,000` saved Month 2 overtime + `₹5,000` saved holding cost), versus `₹12,000` in Months 1–2.

![Optimal Production LP and Shadow Prices](assets/03_production_lp_and_sensitivity.png)

### C. Economic Order Quantity (EOQ) Optimization

- **Annualized Demand:** `2,677,272` units/yr | **Ordering Cost ($S$):** `₹1,50,000` | **Holding Cost ($H$):** `₹5,000/unit/yr`
- **Optimal Order Quantity ($Q^*$):** **`12,674` units** (`211.2` orders/yr, every **`1.73` days**)
- **Minimum Total Relevant Cost:** **`₹6.34 Cr/yr`**

![EOQ Cost Trade-Off Curve](assets/04_eoq_cost_tradeoff_curve.png)

### D. Companion Operations Research (OR) Reference Suite

[`scripts/or_models_reference.py`](scripts/or_models_reference.py) reproduces the companion Excel Solver OR models:
- **Balanced Transportation (3×4):** Min Cost = `904.0`
- **Transportation Example 2 (3×4):** Min Cost = `100.0`
- **Max-Profit Allocation (`Max-Min`):** Max Profit = `4,590.0`
- **5-City Traveling Salesman (TSP):** Optimal Tour `1 → 4 → 3 → 2 → 5 → 1` (`1,165` distance)
- **Classical EOQ (`D=10,000, S=25, H=0.5`):** `1,000.0` units

---

## 4. Quickstart (Run Locally or Deploy to Streamlit Community Cloud)

### Option A — Core Solvers (Zero External Dependencies)

```bash
# 1. Run Maruti Suzuki Forecasting, Multi-Period LP & EOQ Engine
python scripts/maruti_ops_analytics.py

# 2. Run Companion Operations Research Reference Suite
python scripts/or_models_reference.py
```

### Option B — Interactive Streamlit Dashboard (Local & Community Cloud)

```bash
# Install dashboard dependencies
pip install -r requirements.txt

# Launch the interactive executive dashboard locally
streamlit run streamlit_app.py
```

**Deploying to Streamlit Community Cloud (`harshded`):**
1. Push this repository to GitHub under `harshded`.
2. Open [share.streamlit.io](https://share.streamlit.io/) and click **New app**.
3. Select the repository, branch (`main`), and main file path `streamlit_app.py` (or `05-maruti-suzuki-demand-forecasting-optimization/streamlit_app.py` if deployed from a monorepo root).
4. Deploy with `requirements.txt` and update the placeholder badge URL (`https://harshded-maruti-suzuki-ops.streamlit.app`) if a custom subdomain is chosen.

---

## 5. Repository Structure

```text
05-maruti-suzuki-demand-forecasting-optimization/
├── README.md
├── .gitignore
├── requirements.txt
├── streamlit_app.py
├── data/
│   └── maruti_suzuki_monthly_sales_fy25_fy26.csv
├── scripts/
│   ├── maruti_ops_analytics.py
│   └── or_models_reference.py
├── assets/
│   ├── 01_forecasting_models_comparison.png
│   ├── 02_forecast_error_metrics_mape.png
│   ├── 03_production_lp_and_sensitivity.png
│   └── 04_eoq_cost_tradeoff_curve.png
└── docs/
    ├── methodology_and_results.md
    ├── model_results.json
    └── gemini_notebook_upload_pack.md
```

---

## 6. Limitations, Ethics & Role Attribution

- **Role:** **Group Leader / Scrum Master & Lead Operations Analyst** (MBA Semester IV Operations Analytics Group Project — upgraded independently for portfolio publication with real public sales data, multi-period LP reformulation, shadow-price duality, and zero-dependency Python solvers).
- **Limitations:** Cost parameters (`₹65,000` contribution margin, `₹12,000` overtime premium, `₹5,000` holding cost, `210k` regular capacity) are realistic industry-anchored operational assumptions rather than confidential plant-level ERP figures. Extending to model-level mix (SUV vs. Hatchbacks) and seasonal SARIMA/Prophet is a natural next step.