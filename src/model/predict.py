# src/model/predict.py
import joblib, pandas as pd

from src.api.read_json_data import DataHandling, concat
from src.features.feature_engineering import create_features
from src.api.fetch_matches import load_matches_api, mapping, mapping_rodada
from src.pythonanywhere.send_predictions import update_site
from src.preprocess.preprocess import preprocess, load_data_preprocessed


def predict_future_matches():
    df_raw, df_preprocess = load_data_preprocessed()
    X, _ = create_features(df_raw, df_preprocess, is_train=False)

    model = joblib.load("models/catboost_model.pkl")
    df_raw["prob_home_win"] = model.predict_proba(X)[:, 2]
    df_raw["prob_draw"] = model.predict_proba(X)[:, 1]
    df_raw["prob_away_win"] = model.predict_proba(X)[:, 0]

    ### python anywhere
    url = "https://soccerio.pythonanywhere.com/update_results"
    results = df_raw.loc[df_raw['status'] != 'FINISHED'].copy()
    results_json = results.head(10).to_dict(orient='records')
    token='qGlvuGxxPgS7osw9fESqrziDQv3gcVfVQHeOzHl873QA9dktkqD7PQxOvuJC6yAh'
    response = update_site(url, results_json, token)
    print(response)
