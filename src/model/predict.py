# src/model/predict.py
import joblib, pandas as pd

from src.api.read_json_data import DataHandling, concat
from src.features.feature_engineering import create_features
from src.api.fetch_matches import load_matches_api, mapping, mapping_rodada
from src.looker.send_predictions import send_to_looker
from src.preprocess.preprocess import preprocess


def predict_future_matches():
    df_api = load_matches_api([2023, 2024, 2025])

    # 🔹 1.2. Ler e consolidar todos os arquivos JSON com dados históricos
    dh = DataHandling(verbose=True)
    df_raw = dh.data
    df_raw = concat(df_raw, df_api, mapping, mapping_rodada)
    df_raw = df_raw.reset_index(drop=True)
    df_raw['ID'] = df_raw.index + 1

    #df_raw.to_csv('df_raw.csv', sep=';', decimal=',')

    df_raw, df_preprocess = preprocess(df_raw, is_train=False)
    df_preprocess = df_preprocess.reset_index(drop=True)
    df_preprocess['ID'] = df_preprocess.index + 1
    #df_preprocess.to_csv('df_preprocess.csv', sep=';', decimal=',')

    # jogos_futuros = df_raw.loc[df_raw['status'].str.upper() != 'FINISHED'].copy()
    # jogos_futuros = jogos_futuros[['ano', 'data', 'hora', 'rodada', 'status', 'mandante', 'visitante',
    #                            'mandante_half', 'visitante_half', 'mandante_full', 'visitante_full']]
    # jogos_futuros = jogos_futuros.reset_index(drop=True)
    # jogos_futuros['ID'] = jogos_futuros.index + 1
    #
    # jogos_futuros.to_csv('jogos_futuros.csv', sep=';', decimal=',')

    X, _ = create_features(df_raw, df_preprocess, is_train=False)

    #X.to_csv('x.csv', decimal=',', sep=';')
    print(X)
    model = joblib.load("models/catboost_model.pkl")
    df_raw["prob_home_win"] = model.predict_proba(X)[:, 2]
    df_raw["prob_draw"] = model.predict_proba(X)[:, 1]
    df_raw["prob_away_win"] = model.predict_proba(X)[:, 0]
    df_raw.to_csv("predicted.csv", decimal=',', sep=";")
    #send_to_looker(df)
