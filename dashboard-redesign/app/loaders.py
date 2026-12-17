"""Data loading, model loading, scoring and evaluation (all cached)."""
import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))   # lets joblib find src.features

EXTRA = ["customerID", "Churn", "ChurnFlag", "TenureGroup", "ChargeBand", "RiskScore", "RiskLevel"]
LOW, HIGH = 0.30, 0.60   # display thresholds for Low / Medium / High


def risk_level(score):
    return "High" if score >= HIGH else "Medium" if score >= LOW else "Low"


def model_input(df):
    return df.drop(columns=[c for c in EXTRA if c in df.columns])


@st.cache_data(show_spinner="Loading data...")
def load_data():
    df = pd.read_csv(ROOT / "data/processed/telco_clean.csv")
    df["TenureGroup"] = pd.cut(df["tenure"], [-1, 12, 24, 48, 72],
                               labels=["0-12", "13-24", "25-48", "49-72"])
    df["ChargeBand"] = pd.cut(df["MonthlyCharges"], [0, 30, 50, 70, 90, 130],
                              labels=["<=30", "30-50", "50-70", "70-90", "90+"])
    return df


@st.cache_resource(show_spinner="Loading model...")
def load_model():
    return joblib.load(ROOT / "models/churn_model.joblib")


@st.cache_data(show_spinner="Scoring customers...")
def add_scores(df, _model):
    df = df.copy()
    df["RiskScore"] = _model.predict_proba(model_input(df))[:, 1]
    df["RiskLevel"] = pd.Categorical(df["RiskScore"].map(risk_level),
                                     ["Low", "Medium", "High"], ordered=True)
    return df


@st.cache_data(show_spinner="Evaluating model...")
def evaluate(df, _model):
    """Metrics on the same 20% test split used in training (random_state=42)."""
    X, y = model_input(df), df["ChurnFlag"]
    _, Xt, _, yt = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    proba = _model.predict_proba(Xt)[:, 1]
    pred = (proba >= 0.5).astype(int)
    fpr, tpr, _ = roc_curve(yt, proba)
    return dict(accuracy=accuracy_score(yt, pred), precision=precision_score(yt, pred),
                recall=recall_score(yt, pred), f1=f1_score(yt, pred),
                roc_auc=roc_auc_score(yt, proba), cm=confusion_matrix(yt, pred),
                fpr=fpr, tpr=tpr, n=len(yt))
