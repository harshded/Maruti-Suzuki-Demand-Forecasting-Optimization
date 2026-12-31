# Gemini Notebook / NotebookLM Upload Pack

Upload the following sanitized files into a **Gemini Notebook (NotebookLM)** to ground interview preparation, audio overviews, and technical Q&A on this project without exposing any academic PII or unverified assumptions.

## Files to Upload
1. `README.md` — Executive summary, business problem, methodology, and verified results.
2. `docs/methodology_and_results.md` — Full Phase 1 vs. Phase 2 audit, LP mathematical formulation, shadow prices, EOQ math, and OR reference results.
3. `data/maruti_suzuki_monthly_sales_fy25_fy26.csv` — Verified 24-month official Maruti Suzuki monthly sales series (FY25 & FY26).
4. `scripts/maruti_ops_analytics.py` — Zero-dependency forecasting, Simplex LP, and EOQ Python engine.
5. `scripts/or_models_reference.py` — Companion Operations Research solver suite.

## Suggested Grounding Prompts in NotebookLM
- *"Explain in 90 seconds why I upgraded the original coursework BSE stock-price proxy and single-period LP into a multi-period sales-revenue LP with shadow prices."*
- *"Quiz me on Linear Programming duality using the exact shadow prices (`₹12,000` vs. `₹17,000` for Month 3 regular capacity) from this project."*
- *"Draft 3 STAR-format interview stories highlighting demand forecasting (MAPE 5.78%), bottleneck pre-building (`4,018` units), and EOQ inventory optimization."*
