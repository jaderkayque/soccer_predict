# src/model/train.py
from src.features.feature_engineering import create_features
from catboost import CatBoostClassifier
import joblib, pandas as pd
from src.api.read_json_data import DataHandling, concat
from src.api.fetch_matches import load_matches_api, mapping, mapping_rodada
from src.preprocess.preprocess import preprocess


def train_model():

    print("🚀 Iniciando treinamento do modelo...")
    # 🔹 1.1. Carregar histórico de API
    df_api = load_matches_api([2023, 2024, 2025])

    # 🔹 1.2. Ler e consolidar todos os arquivos JSON com dados históricos
    dh = DataHandling(verbose=True)
    df_raw = dh.data
    df_raw = concat(df_raw, df_api, mapping, mapping_rodada)
    df_raw = df_raw.reset_index(drop=True)
    df_raw['ID'] = df_raw.index + 1

    df_preprocess = preprocess(df_raw)
    df_preprocess = df_preprocess.reset_index(drop=True)
    df_preprocess['ID'] = df_preprocess.index + 1


    X, y = create_features(df_raw, df_preprocess)

    model = CatBoostClassifier(iterations=500, depth=6, learning_rate=0.05)
    model.fit(X, y)
    joblib.dump(model, "models/catboost_model.pkl")
    print("✅ Modelo treinado e salvo.")
