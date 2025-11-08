# src/model/predict.py
import joblib, pandas as pd
from src.features.feature_engineering import create_features
from src.api.fetch_matches import load_matches_api
from src.looker.send_predictions import send_to_looker


def predict_future_matches():
    df = load_matches_api([2025])
    X, _ = create_features(df, is_train=False)
    model = joblib.load("models/catboost_model.pkl")
    df["prob_home_win"] = model.predict_proba(X)[:, 0]
    df["prob_draw"] = model.predict_proba(X)[:, 1]
    df["prob_away_win"] = model.predict_proba(X)[:, 2]
    send_to_looker(df)
