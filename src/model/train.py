# src/model/train.py
from src.features.feature_engineering import create_features
from catboost import CatBoostClassifier
import joblib, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
from src.api.read_json_data import DataHandling, concat
from src.api.fetch_matches import load_matches_api, mapping, mapping_rodada
from src.preprocess.preprocess import preprocess
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import os
from datetime import datetime
from src.utils.functions import create_report, calculate_feature_importance, calculate_curve_ks, calculate_curve_roc, calculate_matriz_confusao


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

    df_raw, df_preprocess = preprocess(df_raw)
    df_preprocess = df_preprocess.reset_index(drop=True)
    df_preprocess['ID'] = df_preprocess.index + 1

    X, y = create_features(df_raw, df_preprocess)
    class_labels = sorted(y.unique())

    # 🔹 4. Separar treino e teste (80/20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = CatBoostClassifier(iterations=217, depth=7, learning_rate=0.23408577717468462)
    model.fit(X, y)

    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)

    acc = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)

    report = classification_report(y_test, y_pred, digits=3)

    print("\n📊 **Métricas do Modelo**")
    print(f"Acurácia: {acc:.3f}")
    print("\nMatriz de Confusão:")
    print(cm)
    print("\nRelatório de Classificação:")
    print(report)

    os.makedirs("reports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%Hh%Mmin%Ss")

    confusion_path = f"reports/confusion_matrix_{timestamp}.png"
    fi_path = f"reports/feature_importance_{timestamp}.png"
    roc_path = f"reports/roc_curve_{timestamp}.png"
    ks_path = f"reports/ks_curve_{timestamp}.png"
    report_path = f"reports/report_{timestamp}.html"

    auc_values = calculate_curve_roc(class_labels, y_test, y_pred_proba, roc_path)
    ks_values = calculate_curve_ks(class_labels, y_test, y_pred_proba, ks_path)
    df_fi = calculate_feature_importance(model, X_train, y_train, fi_path)
    calculate_matriz_confusao(y_test, y, y_pred, confusion_path)
    create_report(df_fi, acc, auc_values, ks_values, report_path, confusion_path, roc_path, ks_path, fi_path, timestamp)

    joblib.dump(model, "models/catboost_model.pkl")
    print("✅ Modelo treinado e salvo.")
