# src/model/predict.py
import joblib, pandas as pd
from features.feature_engineering import create_features
from api.fetch_matches import get_future_matches
from looker.send_predictions import send_to_looker

def predict_future_matches():
    df = get_future_matches()
    X, _ = create_features(df, is_train=False)
    model = joblib.load("models/catboost_model.pkl")
    df["prob_home_win"] = model.predict_proba(X)[:, 0]
    df["prob_draw"] = model.predict_proba(X)[:, 1]
    df["prob_away_win"] = model.predict_proba(X)[:, 2]
    send_to_looker(df)
