# src/model/retrain.py
import os
import joblib
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score
from src.features.feature_engineering import create_features
from src.api.fetch_matches import load_matches_api

MODEL_PATH = "models/catboost_model.pkl"
DATA_PATH = "data/processed/historico_jogos.csv"


def retrain_model():
    print("🔁 Iniciando retreinamento do modelo...")

    # 1️⃣ Buscar novos resultados via API
    df_novos = load_matches_api([2023, 2024, 2025])
    if df_novos.empty:
        print("⚠️ Nenhum novo jogo finalizado encontrado.")
        return

    # 2️⃣ Carregar histórico existente
    if os.path.exists(DATA_PATH):
        df_hist = pd.read_csv(DATA_PATH)
        df_total = pd.concat([df_hist, df_novos], ignore_index=True).drop_duplicates(subset=["match_id"])
    else:
        df_total = df_novos

    # 3️⃣ Recriar features
    X, y = create_features(df_total)

    # 4️⃣ Divisão treino/teste
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # 5️⃣ Treinar novo modelo
    model_new = CatBoostClassifier(
        iterations=500,
        depth=6,
        learning_rate=0.05,
        loss_function="MultiClass",
        verbose=False
    )
    model_new.fit(X_train, y_train)

    # 6️⃣ Avaliar modelo novo
    y_pred_new = model_new.predict(X_test)
    f1_new = f1_score(y_test, y_pred_new, average="weighted")

    print(f"📈 F1-score do novo modelo: {f1_new:.4f}")

    # 7️⃣ Carregar modelo anterior para comparação
    if os.path.exists(MODEL_PATH):
        model_old = joblib.load(MODEL_PATH)
        y_pred_old = model_old.predict(X_test)
        f1_old = f1_score(y_test, y_pred_old, average="weighted")
        print(f"📉 F1-score do modelo antigo: {f1_old:.4f}")
    else:
        f1_old = 0

    # 8️⃣ Substituir modelo se melhorar
    if f1_new >= f1_old:
        joblib.dump(model_new, MODEL_PATH)
        df_total.to_csv(DATA_PATH, index=False)
        print("✅ Novo modelo salvo e histórico atualizado.")
    else:
        print("⚠️ Novo modelo teve performance inferior. Mantendo modelo antigo.")

    print("🏁 Retreinamento concluído.")


if __name__ == "__main__":
    retrain_model()
