# Customer Churn Analysis & Prediction

Live app: https://churn-insights-dashboard.streamlit.app/

## Objective
Understand which telecom customers leave and flag those at risk.

## Features
- Dark analytics dashboard with 8 pages: Executive Overview, Customer Analysis, Churn Analysis, Revenue Insights, ML Prediction, Customer Risk Analysis, Data Explorer, About.
- Global filters, interactive Plotly charts and CSV downloads.
- Churn prediction with risk level and live model metrics.

## Dataset
[IBM Telco Customer Churn](https://github.com/IBM/telco-customer-churn-on-icp4d): sample data, 7,043 customers, 21 columns, target `Churn` (26.5% yes).

## Structure
`data/` datasets, `notebooks/` analysis, `src/` preprocessing, `models/` saved model, `app/` dashboard (`app.py`, `views.py`, `loaders.py`, `theme.py`), `.streamlit/` theme, `reports/` insights.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app/app.py
```
To rebuild the model, run notebooks 01, 02 and 03 in order.

## Results (test set)
| Metric | Logistic Regression | Random Forest |
|---|---|---|
| Accuracy | 0.739 | 0.759 |
| Precision | 0.505 | 0.531 |
| Recall | 0.783 | 0.767 |
| F1 | 0.614 | 0.628 |
| ROC-AUC | 0.842 | 0.840 |

Logistic Regression was selected: higher cross-validated recall (0.801 vs 0.770) and easier to explain.

## Insights and limitations
See [reports/business_insights.md](reports/business_insights.md). The data is IBM sample data, and findings are associations, not proven causes.

## Screenshots
Add dashboard images to `screenshots/`.
