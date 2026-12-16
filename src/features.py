from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

ADDONS = ["OnlineSecurity", "OnlineBackup", "DeviceProtection",
          "TechSupport", "StreamingTV", "StreamingMovies"]
NUMERIC = ["tenure", "MonthlyCharges", "TotalCharges", "NumAddOns"]


def add_features(df):
    df = df.copy()
    df["NumAddOns"] = (df[ADDONS] == "Yes").sum(axis=1)
    df["AutoPayment"] = df["PaymentMethod"].str.contains("automatic").map({True: "Yes", False: "No"})
    return df


def categorical_columns(df):
    return [c for c in df.columns if c not in NUMERIC]


def build_preprocessor():
    encode_scale = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore", drop="if_binary"), categorical_columns),
    ])
    return Pipeline([
        ("features", FunctionTransformer(add_features)),
        ("prep", encode_scale),
    ])
