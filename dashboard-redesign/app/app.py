import streamlit as st

st.set_page_config(page_title="Churn Insights", page_icon=":material/insights:", layout="wide")

import theme, views
from loaders import add_scores, load_data, load_model

theme.apply_theme()

try:
    model = load_model()
    df = add_scores(load_data(), model)
except Exception as err:   # clear message instead of a stack trace
    st.error(f"Could not load the data or model: {err}")
    st.stop()

pages = [
    st.Page(lambda: views.overview(fdf), title="Executive Overview", icon=":material/dashboard:", url_path="overview", default=True),
    st.Page(lambda: views.customers(fdf), title="Customer Analysis", icon=":material/groups:", url_path="customers"),
    st.Page(lambda: views.churn(fdf), title="Churn Analysis", icon=":material/trending_down:", url_path="churn"),
    st.Page(lambda: views.revenue(fdf), title="Revenue Insights", icon=":material/payments:", url_path="revenue"),
    st.Page(lambda: views.prediction(df, model), title="ML Prediction", icon=":material/psychology:", url_path="prediction"),
    st.Page(lambda: views.risk(fdf), title="Customer Risk Analysis", icon=":material/warning:", url_path="risk"),
    st.Page(lambda: views.explorer(fdf), title="Data Explorer", icon=":material/table_view:", url_path="explorer"),
    st.Page(views.about, title="About Project", icon=":material/info:", url_path="about"),
]
page = st.navigation(pages)

with st.sidebar:
    st.markdown("### Global filters")
    contracts = st.multiselect("Contract", sorted(df["Contract"].unique()), default=sorted(df["Contract"].unique()),
                               help="Applies to every page except ML Prediction")
    internet = st.multiselect("Internet service", sorted(df["InternetService"].unique()),
                              default=sorted(df["InternetService"].unique()))
    tenure = st.slider("Tenure (months)", 0, 72, (0, 72))

fdf = df[df["Contract"].isin(contracts) & df["InternetService"].isin(internet) & df["tenure"].between(*tenure)]
page.run()
