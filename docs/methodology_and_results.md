# Methodology, Technical Audit & Verified Results

## 1. Two-Phase Evolution: Academic Baseline → Production-Grade Upgrade

This repository transparently documents **both** the original MBA Operations Analytics coursework baseline and the **corrected, production-grade operations model** built to resolve two critical real-world methodological flaws discovered during technical review.

| Dimension | Phase 1 — Academic Coursework Baseline | Phase 2 — Upgraded Production Model (`scripts/maruti_ops_analytics.py`) |
|---|---|---|
| **Demand Series (Apr 2024 – Mar 2026)** | BSE closing stock price (`MARUTI.BSE`, ₹10,867–₹16,704) used as a demand proxy | **Official Maruti Suzuki monthly total vehicle dispatches** (Domestic PV + LCV + OEM + Exports: `2,234,266` in FY25 → `2,422,713` in FY26, `+8.43% YoY`) |
| **Forecasting Benchmark** | 4 models in Excel (SMA, WMA, ESM $\alpha=0.5$, Linear Regression); best MAPE `7.13%` | 6 models in Python (SMA, WMA, ESM $\alpha=0.50$, **grid-searched ESM $\alpha=0.55$**, Holt Trend, Linear Regression); best MAPE **`5.78%`** |
| **LP Objective Function** | Single-period `Max Z = 50,000X − 5,000I` (flaw: awarded margin to *produced* units `X`, making overproduction trivially optimal) | **3-Month Multi-Period Sales-Revenue LP** (`Max Σ [65,000·S_t − 12,000·O_t − 5,000·I_t]`, `S_t ≤ D_t`) with Regular/Overtime/Storage/Safety-Stock constraints |
| **Sensitivity Analysis** | Point solution only (`X = 15,000`, `I = 1,283`, `Z = ₹74.36 Cr`) | **Exact Simplex Shadow Prices (Dual Variables)** + 4 Demand Shock Scenarios (`-10%`, `Base`, `+5%`, `+10%`) |
| **Inventory Model (EOQ)** | `D = 13,717`, `S = ₹10,000`, `H = ₹5,000` → `EOQ = 234.24` | Annualized forecast `D = 2,677,272`, `S = ₹1,50,000`, `H = ₹5,000/yr` → **`EOQ = 12,674` units** + full cost trade-off curve |

---

## 2. Verified Dataset Summary (FY 2024–25 & FY 2025–26)

Source: Official Maruti Suzuki India Limited monthly wholesale dispatch press releases (`marutisuzuki.com`), covering 24 consecutive months (`data/maruti_suzuki_monthly_sales_fy25_fy26.csv`).

- **FY 2024–25 Total Dispatches:** `2,234,266` units (monthly min `168,089` in Apr 2024; peak `212,251` in Jan 2025)
- **FY 2025–26 Total Dispatches:** `2,422,713` units (monthly min `167,993` in Jun 2025; peak `236,963` in Jan 2026)
- **YoY Volume Growth:** **`+8.43%`** (`+188,447` vehicles)
- **24-Month Cumulative Volume:** `4,656,979` vehicles

---

## 3. Forecasting Model Comparison (Verified Outputs)

| Model | Apr 2026 Forecast (Units) | MAD (Units) | RMSE (Units) | MAPE (%) |
|---|---:|---:|---:|---:|
| **ESM (Optimal $\alpha = 0.55$)** *(Winner)* | **223,106** | **11,586.1** | **14,910.7** | **5.78%** |
| ESM ($\alpha = 0.50$ baseline) | 222,853 | 11,742.6 | 15,104.0 | 5.85% |
| Linear Regression (`Y = 168,616.91 + 2,033.91·t`) | 219,465 | 11,655.5 | 14,744.4 | 5.98% |
| WMA (3-Month, weights `0.5 / 0.3 / 0.2`) | 224,217 | 12,272.3 | 15,451.5 | 6.11% |
| Holt Double Exponential Smoothing ($\alpha = 0.90, \beta = 0.10$) | 227,772 | 12,252.3 | 15,469.2 | 6.16% |
| SMA (3-Month) | 225,403 | 12,955.3 | 16,239.0 | 6.45% |

**Key Analytical Insight:** Grid-searched Single Exponential Smoothing ($\alpha = 0.55$) outperforms all moving-average and trend benchmarks on MAPE (`5.78%`) and MAD (`11,586` units), balancing rapid adaptation to festive/Q3-Q4 demand surges against month-to-month dispatch noise. For multi-month production capacity planning (Q1 FY2026–27), Holt's trend projection (`227,772`, `230,895`, `234,018` units) provides a conservative upward-trending stress input for the LP.

---

## 4. Fixed Multi-Period Aggregate Production & Inventory LP (Q1 FY2026–27)

### Mathematical Formulation
For months $t \in \{1, 2, 3\}$ (Apr–Jun 2026), choose regular production $R_t$, overtime production $O_t$, ending inventory $I_t$, and units sold $S_t$:

$$\max Z = \sum_{t=1}^{3} \left( 65{,}000\,S_t - 12{,}000\,O_t - 5{,}000\,I_t \right)$$

Subject to:
- **Regular Capacity:** $R_t \le 210{,}000$ units/month
- **Overtime Capacity:** $O_t \le 25{,}000$ units/month
- **Yard Storage Capacity:** $I_t \le 30{,}000$ units/month
- **Sales-Demand Cap:** $S_t \le D_t$ *(margin earned strictly on sold units)*
- **Inventory Balance:** $I_t = I_{t-1} + R_t + O_t - S_t$ with $I_0 = 5{,}000$ and ending safety stock $I_3 \ge 5{,}000$
- **Non-Negativity:** $R_t, O_t, I_t, S_t \ge 0$

### Optimal Production Schedule (`Z* = ₹4,422.72 Cr`)

| Month | Forecast Demand ($D_t$) | Regular Prod ($R_t$) | Overtime Prod ($O_t$) | Ending Inv ($I_t$) | Units Sold ($S_t$) | Unmet Demand |
|---|---:|---:|---:|---:|---:|---:|
| **Apr 2026 (M1)** | 227,772 | 210,000 | 12,772 | 0 | 227,772 | 0 |
| **May 2026 (M2)** | 230,895 | 210,000 | 24,913 | **4,018** | 230,895 | 0 |
| **Jun 2026 (M3)** | 234,018 | 210,000 | **25,000** *(at cap)* | 5,000 | 234,018 | 0 |
| **Q1 Total** | **692,685** | **630,000** | **62,685** | — | **692,685** | **0** |

### Shadow Prices (Dual Sensitivity Analysis)
- **Regular Capacity M1 & M2:** **`₹12,000 / unit`** — each additional unit of regular capacity directly displaces ₹12,000 of overtime premium.
- **Regular Capacity M3 (Bottleneck):** **`₹17,000 / unit`** — each additional unit of regular capacity in Month 3 avoids *both* ₹12,000 of Month 2 overtime *and* ₹5,000 of Month 2→3 inventory holding cost.
- **Overtime Capacity M3:** **`₹5,000 / unit`** — relaxing Month 3's overtime cap avoids pre-building and holding a unit from Month 2.
- **Ending Safety Stock ($I_3 \ge 5{,}000$):** **`−₹22,000 / unit`** — holding one extra unit of mandatory ending buffer costs ₹12k M2 OT + ₹5k M2 holding + ₹5k M3 holding.

---

## 5. Economic Order Quantity (EOQ) Model

For vehicle assembly kit / component replenishment scaled to the winning annualized forecast (`D = 2,677,272` units/yr, ordering/setup cost `S = ₹1,50,000`, holding cost `H = ₹5,000/unit/yr`):

$$Q^* = \sqrt{\frac{2DS}{H}} = \sqrt{\frac{2 \times 2{,}677{,}272 \times 150{,}000}{5{,}000}} \approx \mathbf{12{,}674.24\text{ units}}$$

- **Optimal Replenishment Frequency:** `211.2` orders/year (every **`1.73` days** — consistent with high-throughput automotive JIT/JIS assembly).
- **Minimum Total Relevant Annual Cost:** **`₹6.34 Cr`** (`₹3.17 Cr` ordering + `₹3.17 Cr` holding).

---

## 6. Companion Operations Research (OR) Reference Suite

Reproduced in `scripts/or_models_reference.py` from the MBA Operations Analytics Excel Solver workbook (`Descriptive Statistics OPA.xlsx`):

| OR Problem Type | Dimensions | Solver Method | Verified Optimal Result |
|---|---|---|---|
| **Balanced Transportation** | 3 Plants × 4 Destinations (`Supply = Demand = 35`) | Exact Simplex LP | Min Cost = **`904.0`** |
| **Transportation (Example 2)** | 3 Plants × 4 Destinations (`Supply = Demand = 17`) | Exact Simplex LP | Min Cost = **`100.0`** |
| **Profit-Max Allocation (`Max-Min`)** | 3 Plants × 4 Markets (`700` units) | Exact Simplex LP | Max Profit = **`4,590.0`** |
| **5-City Traveling Salesman (TSP)** | 5-node asymmetric distance matrix | Exact Permutation Search | Optimal Tour `1 → 4 → 3 → 2 → 5 → 1` (**`1,165`**) |
| **Classical EOQ Reference** | `D = 10,000`, `S = 25`, `H = 0.5` (`10%` of `C=5`) | Closed-Form EOQ | **`1,000.0`** units |
