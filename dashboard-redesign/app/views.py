"""One function per dashboard page."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from loaders import HIGH, LOW, evaluate, model_input, risk_level
from src.features import ADDONS
from theme import C, CHURN_COLORS, RISK_COLORS, kpi, pill


def show(fig, height=340):
    fig.update_layout(height=height)
    st.plotly_chart(fig, width="stretch")


def rate_table(df, col):
    t = df.groupby(col, observed=True)["ChurnFlag"].agg(["mean", "count"]).reset_index()
    t.columns = [col, "Churn rate (%)", "Customers"]
    t["Churn rate (%)"] *= 100
    return t


def rate_bar(df, col, title):
    t = rate_table(df, col)
    fig = px.bar(t, x=col, y="Churn rate (%)", text="Churn rate (%)", hover_data=["Customers"],
                 color_discrete_sequence=[C["rose"]], title=title)
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(yaxis_range=[0, t["Churn rate (%)"].max() * 1.25 + 1], xaxis_title=None)
    show(fig)


def count_bar(df, col, title, color="Churn"):
    t = df.groupby([col, color], observed=True).size().reset_index(name="Customers")
    show(px.bar(t, x=col, y="Customers", color=color, color_discrete_map=CHURN_COLORS,
                title=title, barmode="stack"))


def heat(df, rows, cols, values, title, fmt=".1f"):
    p = df.pivot_table(index=rows, columns=cols, values=values, aggfunc="mean" if values == "ChurnFlag" else "size", observed=True)
    if values == "ChurnFlag":
        p = p * 100
    fig = px.imshow(p, text_auto=fmt, aspect="auto", title=title,
                    color_continuous_scale=[C["card"], C["rose"]] if values == "ChurnFlag" else [C["card"], C["sky"]])
    show(fig)


def empty_guard(df):
    if df.empty:
        st.warning("No customers match the current filters.")
        st.stop()


# ---------------------------------------------------------------- pages
def overview(df):
    st.title("Executive Overview")
    empty_guard(df)
    total, lost = len(df), int(df["ChurnFlag"].sum())
    cols = st.columns(6)
    kpi(cols[0], "Total customers", f"{total:,}")
    kpi(cols[1], "Churned", f"{lost:,}", accent=C["rose"])
    kpi(cols[2], "Active", f"{total - lost:,}", accent=C["green"])
    kpi(cols[3], "Churn rate", f"{lost / total:.1%}", accent=C["rose"])
    kpi(cols[4], "Retention rate", f"{1 - lost / total:.1%}", accent=C["green"])
    kpi(cols[5], "Avg monthly charge", f"${df['MonthlyCharges'].mean():,.2f}", accent=C["purple"])
    st.write("")
    a, b = st.columns(2)
    with a:
        show(px.pie(df, names="Churn", hole=0.6, color="Churn", color_discrete_map=CHURN_COLORS,
                    title="Churned vs retained customers"))
    with b:
        count_bar(df, "Contract", "Customers by contract type")
    c, d = st.columns(2)
    with c:
        count_bar(df, "InternetService", "Customers by internet service")
    with d:
        show(px.histogram(df, x="tenure", color="Churn", nbins=24, color_discrete_map=CHURN_COLORS,
                          barmode="overlay", opacity=0.75, title="Tenure distribution (months)"))
    with st.expander("Key business insights", expanded=True):
        for col in ["Contract", "PaymentMethod", "InternetService", "TenureGroup"]:
            t = rate_table(df, col).sort_values("Churn rate (%)", ascending=False).iloc[0]
            st.markdown(f"- Highest churn by **{col}**: **{t[col]}** at **{t['Churn rate (%)']:.1f}%** "
                        f"({int(t['Customers']):,} customers).")
        st.caption("Findings are associations in the data, not proven causes.")


def customers(df):
    st.title("Customer Analysis")
    empty_guard(df)
    a, b = st.columns(2)
    with a:
        show(px.pie(df, names="gender", hole=0.55, title="Gender distribution"))
    with b:
        count_bar(df, "SeniorCitizen", "Senior citizens (Yes/No)")
    c, d = st.columns(2)
    with c:
        m = df.melt(value_vars=["Partner", "Dependents"], var_name="Attribute", value_name="Answer")
        t = m.groupby(["Attribute", "Answer"]).size().reset_index(name="Customers")
        show(px.bar(t, x="Attribute", y="Customers", color="Answer", barmode="group",
                    title="Partner and dependents"))
    with d:
        show(px.histogram(df, x="tenure", nbins=24, title="Customer tenure (months)"))
    e, f = st.columns(2)
    with e:
        show(px.pie(df, names="InternetService", hole=0.55, title="Internet service"))
    with f:
        heat(df, "TenureGroup", "Contract", "ChargeBand", "Segments: tenure group x contract (customers)", fmt="d")


def churn(df):
    st.title("Churn Analysis")
    empty_guard(df)
    a, b = st.columns(2)
    with a:
        rate_bar(df, "Contract", "Churn rate by contract")
    with b:
        rate_bar(df, "PaymentMethod", "Churn rate by payment method")
    c, d = st.columns(2)
    with c:
        rate_bar(df, "InternetService", "Churn rate by internet service")
    with d:
        rate_bar(df, "gender", "Churn rate by gender")
    e, f = st.columns(2)
    with e:
        d2 = df.assign(Months=pd.cut(df["tenure"], range(-1, 78, 6)).map(lambda i: int(i.right)))
        t = rate_table(d2, "Months")
        fig = px.line(t, x="Months", y="Churn rate (%)", markers=True, title="Churn rate by tenure (6-month steps)")
        show(fig)
    with f:
        rate_bar(df, "ChargeBand", "Churn rate by monthly charges ($)")
    g, h = st.columns(2)
    with g:
        heat(df, "Contract", "InternetService", "ChurnFlag", "Churn rate (%): contract x internet service")
    with h:
        lost = df[df["ChurnFlag"] == 1]
        show(px.pie(lost, names="Contract", hole=0.55, title="Where churned customers come from"))


def revenue(df):
    st.title("Revenue Insights")
    empty_guard(df)
    active, lost = df[df["ChurnFlag"] == 0], df[df["ChurnFlag"] == 1]
    cols = st.columns(4)
    kpi(cols[0], "Total billed revenue", f"${df['TotalCharges'].sum():,.0f}", "sum of TotalCharges")
    kpi(cols[1], "Avg monthly charge", f"${df['MonthlyCharges'].mean():,.2f}", "per customer", C["purple"])
    kpi(cols[2], "Monthly revenue: active", f"${active['MonthlyCharges'].sum():,.0f}", "recurring", C["green"])
    kpi(cols[3], "Monthly revenue: churned", f"${lost['MonthlyCharges'].sum():,.0f}", "from customers who left", C["rose"])
    st.write("")
    a, b = st.columns(2)
    with a:
        t = df.groupby(["Contract", "Churn"], observed=True)["MonthlyCharges"].sum().reset_index()
        show(px.bar(t, x="Contract", y="MonthlyCharges", color="Churn", barmode="group",
                    color_discrete_map=CHURN_COLORS, title="Monthly revenue by contract"))
    with b:
        show(px.histogram(df, x="MonthlyCharges", color="Churn", nbins=30, barmode="overlay",
                          opacity=0.75, color_discrete_map=CHURN_COLORS, title="Monthly charges distribution"))
    c, d = st.columns(2)
    with c:
        t = df.groupby("ChargeBand", observed=True).agg(Customers=("ChurnFlag", "size"),
                                                         Revenue=("MonthlyCharges", "sum")).reset_index()
        show(px.bar(t, x="ChargeBand", y="Revenue", hover_data=["Customers"], title="Monthly revenue by charge band"))
    with d:
        t = df.groupby("TenureGroup", observed=True)["TotalCharges"].mean().reset_index()
        show(px.bar(t, x="TenureGroup", y="TotalCharges", title="Average total charges by tenure group"))
    st.caption("Monthly revenue of churned customers is the recurring revenue they were paying when they left.")


def prediction(df, model):
    st.title("ML Prediction")
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Customer profile")
        a, b = st.columns(2)
        row = {}
        for name in ["gender", "SeniorCitizen", "Partner", "Dependents", "Contract", "PaperlessBilling", "PaymentMethod"]:
            row[name] = a.selectbox(name, sorted(df[name].unique()))
        row["tenure"] = b.slider("Tenure (months)", 0, 72, 12, help="Months with the company")
        row["MonthlyCharges"] = b.number_input("Monthly charges ($)", 0.0, 200.0, 70.0)
        row["TotalCharges"] = b.number_input("Total charges ($)", 0.0, 10000.0,
                                             float(row["tenure"] * row["MonthlyCharges"]))
        row["PhoneService"] = b.selectbox("PhoneService", ["Yes", "No"])
        row["MultipleLines"] = b.selectbox("MultipleLines", ["No", "Yes"]) if row["PhoneService"] == "Yes" else "No phone service"
        row["InternetService"] = b.selectbox("InternetService", ["Fiber optic", "DSL", "No"])
        for name in ADDONS:
            row[name] = "No internet service" if row["InternetService"] == "No" else a.selectbox(name, ["No", "Yes"])
        go_btn = st.button("Predict churn", type="primary")
    with right:
        st.subheader("Result")
        if go_btn:
            X = pd.DataFrame([row])
            score = float(model.predict_proba(X)[0, 1])
            level = risk_level(score)
            st.metric("Churn probability score", f"{score:.0%}")
            st.markdown(pill(f"{level} risk", RISK_COLORS[level]), unsafe_allow_html=True)
            st.progress(score)
            st.write(f"Predicted outcome: **{'Churn' if score >= 0.5 else 'Stay'}** (cut-off 50%).")
            st.caption(f"Risk bands: Low below {LOW:.0%}, Medium {LOW:.0%} to {HIGH:.0%}, High {HIGH:.0%}+. "
                       "The model uses balanced class weights, so treat the score as a risk ranking, not an exact probability.")
            clf = model.named_steps["model"]
            if hasattr(clf, "coef_"):
                prep = model.named_steps["preprocessor"]
                vals = prep.transform(X)
                vals = vals.toarray()[0] if hasattr(vals, "toarray") else vals[0]
                names = prep.named_steps["prep"].get_feature_names_out()
                contrib = pd.Series(clf.coef_[0] * vals, index=[n.split("__", 1)[-1] for n in names])
                top = contrib.reindex(contrib.abs().sort_values(ascending=False).index).head(6)
                fig = px.bar(top[::-1], orientation="h", title="Top factors in this prediction",
                             color=(top[::-1] > 0).map({True: "Raises risk", False: "Lowers risk"}),
                             color_discrete_map={"Raises risk": C["rose"], "Lowers risk": C["green"]})
                fig.update_layout(showlegend=True, xaxis_title="Contribution", yaxis_title=None, legend_title=None)
                show(fig, 300)
        else:
            st.info("Fill in the profile and click **Predict churn**.")
    st.divider()
    st.subheader("Model performance")
    m = evaluate(df, model)
    cols = st.columns(5)
    for c, (k, label) in zip(cols, [("accuracy", "Accuracy"), ("precision", "Precision"), ("recall", "Recall"),
                                    ("f1", "F1-score"), ("roc_auc", "ROC-AUC")]):
        kpi(c, label, f"{m[k]:.3f}")
    st.caption(f"Computed live on the held-out test split ({m['n']:,} customers, 50% cut-off).")
    a, b = st.columns(2)
    with a:
        fig = px.imshow(m["cm"], text_auto=True, x=["Pred. stay", "Pred. churn"], y=["Actual stay", "Actual churn"],
                        color_continuous_scale=[C["card"], C["sky"]], title="Confusion matrix")
        show(fig)
    with b:
        fig = go.Figure([go.Scatter(x=m["fpr"], y=m["tpr"], name="Model", line=dict(color=C["sky"])),
                         go.Scatter(x=[0, 1], y=[0, 1], name="Random", line=dict(color=C["muted"], dash="dash"))])
        fig.update_layout(title="ROC curve", xaxis_title="False positive rate", yaxis_title="True positive rate")
        show(fig)


def risk(df):
    st.title("Customer Risk Analysis")
    active = df[df["ChurnFlag"] == 0]
    empty_guard(active)
    high = active[active["RiskLevel"] == "High"]
    cols = st.columns(4)
    kpi(cols[0], "Active customers scored", f"{len(active):,}")
    kpi(cols[1], "High risk", f"{len(high):,}", f"{len(high) / len(active):.1%} of active", C["rose"])
    kpi(cols[2], "Monthly revenue at risk", f"${high['MonthlyCharges'].sum():,.0f}", "high-risk customers", C["amber"])
    kpi(cols[3], "Avg risk score", f"{active['RiskScore'].mean():.0%}", accent=C["purple"])
    st.write("")
    a, b = st.columns(2)
    with a:
        show(px.histogram(active, x="RiskScore", nbins=30, color="RiskLevel", color_discrete_map=RISK_COLORS,
                          title="Risk score distribution (active customers)"))
    with b:
        t = active.groupby("RiskLevel", observed=True).size().reset_index(name="Customers")
        show(px.bar(t, x="RiskLevel", y="Customers", color="RiskLevel", color_discrete_map=RISK_COLORS,
                    title="Customers by risk level"))
    c, d = st.columns(2)
    with c:
        t = active.groupby(["Contract", "RiskLevel"], observed=True).size().reset_index(name="Customers")
        show(px.bar(t, x="Contract", y="Customers", color="RiskLevel", color_discrete_map=RISK_COLORS,
                    barmode="stack", title="Risk level by contract"))
    with d:
        t = active.groupby(["TenureGroup", "RiskLevel"], observed=True).size().reset_index(name="Customers")
        show(px.bar(t, x="TenureGroup", y="Customers", color="RiskLevel", color_discrete_map=RISK_COLORS,
                    barmode="stack", title="Risk level by tenure group"))
    with st.expander("Retention opportunities", expanded=True):
        if len(high):
            top = high["Contract"].value_counts()
            st.markdown(f"- **{len(high):,}** active customers are high risk; most are on **{top.index[0]}** contracts "
                        f"({top.iloc[0]:,}).")
            st.markdown(f"- **{(high['tenure'] <= 12).sum():,}** of them are in their first 12 months.")
            st.markdown(f"- They pay **${high['MonthlyCharges'].sum():,.0f}** per month in total.")
            st.caption("Ideas to test with a control group: onboarding check-ins, yearly-contract offers, support bundles.")
        else:
            st.write("No high-risk customers under the current filters.")
    st.caption("Scores come from the trained model. Customers that were part of its training data are scored too, "
               "so treat the list as a prioritised starting point, not a guarantee.")
    cols_show = ["customerID", "RiskScore", "RiskLevel", "Contract", "tenure", "MonthlyCharges", "InternetService", "PaymentMethod"]
    top = high.sort_values("RiskScore", ascending=False)[cols_show]
    st.subheader("Highest-risk active customers")
    st.dataframe(top.head(50), width="stretch", hide_index=True,
                 column_config={"RiskScore": st.column_config.ProgressColumn("RiskScore", min_value=0, max_value=1, format="%.2f")})
    st.download_button("Download high-risk list (CSV)", top.to_csv(index=False).encode(), "high_risk_customers.csv", "text/csv")


def explorer(df):
    st.title("Data Explorer")
    empty_guard(df)
    q = st.text_input("Search customerID", placeholder="e.g. 7590")
    a, b = st.columns(2)
    churn_f = a.multiselect("Churn", ["Yes", "No"], default=["Yes", "No"])
    pay = b.multiselect("Payment method", sorted(df["PaymentMethod"].unique()), default=sorted(df["PaymentMethod"].unique()))
    choose = st.multiselect("Columns to show", list(df.columns), default=[c for c in df.columns if c not in ("ChurnFlag", "TenureGroup", "ChargeBand")])
    view = df[df["Churn"].isin(churn_f) & df["PaymentMethod"].isin(pay)]
    if q:
        view = view[view["customerID"].str.contains(q, case=False, na=False)]
    cols = st.columns(4)
    kpi(cols[0], "Rows shown", f"{len(view):,}")
    kpi(cols[1], "Columns", f"{df.shape[1]}", accent=C["purple"])
    kpi(cols[2], "Missing values", f"{int(df.isna().sum().sum())}", accent=C["green"])
    kpi(cols[3], "Duplicate rows", f"{int(df.duplicated().sum())}", accent=C["amber"])
    st.write("")
    st.dataframe(view[choose] if choose else view, width="stretch", hide_index=True)
    st.download_button("Download shown data (CSV)", (view[choose] if choose else view).to_csv(index=False).encode(),
                       "churn_data.csv", "text/csv")
    with st.expander("Missing values by column"):
        st.dataframe(df.isna().sum().rename("Missing").to_frame(), width="stretch")


def about():
    st.title("About Project")
    st.markdown("""
**Overview.** An end-to-end customer churn analysis and prediction project: data cleaning, exploratory analysis,
model comparison and this interactive dashboard.

**Business problem.** Customers who leave cost revenue. The goal is to understand who leaves, why that might happen,
and which current customers deserve attention first.

**Dataset.** [IBM Telco Customer Churn](https://github.com/IBM/telco-customer-churn-on-icp4d): sample data with
7,043 customers and 21 columns. The target is `Churn`. Because it is sample data, results may not match a real company.
""")
    with st.expander("Data cleaning and preprocessing"):
        st.markdown("- `TotalCharges` converted to numbers; 11 blanks (all tenure 0) filled with 0.\n"
                    "- `SeniorCitizen` mapped from 0/1 to No/Yes; `Churn` encoded as `ChurnFlag`.\n"
                    "- Scaling and one-hot encoding happen inside a scikit-learn pipeline, fitted on training data only.")
    with st.expander("Exploratory data analysis"):
        st.markdown("Churn was compared across demographics, contract, payment method, internet service, tenure and charges.")
    with st.expander("Machine learning methodology", expanded=True):
        st.markdown("- Logistic Regression and Random Forest were compared with 5-fold cross-validation and a held-out test set.\n"
                    "- Logistic Regression was chosen for higher recall and easier explanation.\n"
                    "- Metrics on the Prediction page are computed live, not typed in.\n"
                    "- Limitations: no dates or reasons for leaving; findings are associations, not causes.")
    st.markdown("**Technologies:** Python, Pandas, NumPy, Matplotlib and Seaborn (notebooks), Plotly, Scikit-learn, Streamlit.")
