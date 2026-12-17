<<<<<<< HEAD
# Customer Churn Analysis & Prediction

## Objective
Understand which telecom customers leave and flag those at risk.

## Features
EDA notebooks, two compared models, and a Streamlit dashboard with churn prediction.

## Dataset
[IBM Telco Customer Churn](https://github.com/IBM/telco-customer-churn-on-icp4d): sample data, 7,043 customers, 21 columns, target `Churn` (26.5% yes).

## Structure
`data/` datasets, `notebooks/` analysis, `src/` preprocessing, `models/` saved model, `app/` dashboard, `reports/` insights.

## Run
```bash
pip install -r requirements.txt
streamlit run app/app.py
```
To rebuild, run notebooks 01, 02 and 03 in order.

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
See [reports/business_insights.md](reports/business_insights.md).

## Screenshots
Add dashboard images to `screenshots/`.
=======
# Customer-Churn-Analysis-and-Pridiction
>>>>>>> ba2a87b216ae3f18fdec3c9e286d93276d7c76cd
