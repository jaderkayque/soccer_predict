# src/model/train.py
from features.feature_engineering import create_features
from catboost import CatBoostClassifier
import joblib, pandas as pd
from api.read_json_data import DataHandling


def train_model(df):

    print("🚀 Iniciando treinamento do modelo...")
    # 🔹 1. Ler e consolidar todos os arquivos JSON com dados históricos
    dh = DataHandling(verbose=True)
    df_raw = dh.data

    X, y = create_features(df_raw)

    model = CatBoostClassifier(iterations=500, depth=6, learning_rate=0.05)
    model.fit(X, y)
    joblib.dump(model, "models/catboost_model.pkl")
    print("✅ Modelo treinado e salvo.")
