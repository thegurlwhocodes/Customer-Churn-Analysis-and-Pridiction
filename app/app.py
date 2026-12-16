import sys
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]   # project folder
sys.path.append(str(ROOT))                   # so the model can find src/
from src.features import ADDONS

st.set_page_config(page_title="Customer Churn Dashboard", layout="wide")


@st.cache_data   # load the data once, not on every click
def load_data():
    return pd.read_csv(ROOT / "data/processed/telco_clean.csv")


@st.cache_resource
def load_model():
    return joblib.load(ROOT / "models/churn_model.joblib")


def churn_chart(data, col, box):
    rate = data.groupby(col, as_index=False)["ChurnFlag"].mean()
    rate["Churn rate (%)"] = rate["ChurnFlag"] * 100
    fig = px.bar(rate, x=col, y="Churn rate (%)", text_auto=".1f",
                 title=f"Churn rate by {col}")
    box.plotly_chart(fig)


df, model = load_data(), load_model()
st.title("Customer churn dashboard")
overview, customers, churn, predict, insights = st.tabs(
    ["Overview", "Customers", "Churn analysis", "Prediction", "Business insights"])

with overview:
    total, lost = len(df), int(df["ChurnFlag"].sum())
    c = st.columns(4)
    c[0].metric("Total customers", f"{total:,}")
    c[1].metric("Churned", f"{lost:,}")
    c[2].metric("Retention rate", f"{1 - lost / total:.1%}")
    c[3].metric("Churn rate", f"{lost / total:.1%}")
    st.plotly_chart(px.pie(df, names="Churn", hole=0.5, title="Stayed vs left"))

with customers:
    col = st.selectbox("Show customers by", ["gender", "SeniorCitizen", "Partner",
                       "Dependents", "Contract", "InternetService", "PaymentMethod"])
    st.plotly_chart(px.histogram(df, x=col, title=f"Customers by {col}"))

with churn:
    contracts = st.multiselect("Contract type", sorted(df["Contract"].unique()),
                               default=sorted(df["Contract"].unique()))
    view = df[df["Contract"].isin(contracts)]
    if view.empty:
        st.info("Select at least one contract type.")
    else:
        col = st.selectbox("Compare churn by", ["InternetService", "PaymentMethod",
                           "SeniorCitizen", "TechSupport", "OnlineSecurity", "Contract"])
        left, right = st.columns(2)
        churn_chart(view, col, left)
        right.plotly_chart(px.box(view, x="Churn", y="tenure", title="Tenure in months"))
        st.plotly_chart(px.histogram(view, x="MonthlyCharges", color="Churn",
                                     barmode="overlay", title="Monthly charges"))

with predict:
    left, right = st.columns(2)
    row = {}
    for name in ["gender", "SeniorCitizen", "Partner", "Dependents",
                 "Contract", "PaperlessBilling", "PaymentMethod"]:
        row[name] = left.selectbox(name, sorted(df[name].unique()))

    row["tenure"] = right.slider("Tenure (months)", 0, 72, 12)
    row["MonthlyCharges"] = right.number_input("Monthly charges", 0.0, 200.0, 70.0)
    row["TotalCharges"] = right.number_input(
        "Total charges", 0.0, 10000.0, float(row["tenure"] * row["MonthlyCharges"]))

    row["PhoneService"] = right.selectbox("PhoneService", ["Yes", "No"])
    if row["PhoneService"] == "Yes":
        row["MultipleLines"] = right.selectbox("MultipleLines", ["No", "Yes"])
    else:
        row["MultipleLines"] = "No phone service"

    row["InternetService"] = right.selectbox("InternetService", ["Fiber optic", "DSL", "No"])
    for name in ADDONS:
        if row["InternetService"] == "No":
            row[name] = "No internet service"
        else:
            row[name] = right.selectbox(name, ["No", "Yes"])

    if st.button("Predict churn risk"):
        score = model.predict_proba(pd.DataFrame([row]))[0, 1]
        st.metric("Churn risk score", f"{score:.0%}")
        st.progress(float(score))
        if score >= 0.5:
            st.warning("Flagged as likely to churn. Consider a retention follow-up.")
        else:
            st.success("Not flagged as likely to churn.")
        st.caption("A ranking score from a class-balanced model, not an exact probability.")

with insights:
    st.markdown("""
### Findings
- Month-to-month customers churn at 42.7%, two-year customers at 2.8%.
- 47.4% of customers in their first 12 months churned.
- Fiber optic churn is 41.9%, DSL 19.0%.

### Recommendations to test
- Check in with customers during their first year.
- Offer a benefit for moving to a yearly contract.
- Investigate fiber price and service quality.

### Limitations
These are associations in IBM sample data, not proven causes.
""")
