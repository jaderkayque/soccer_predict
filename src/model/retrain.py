# src/model/retrain.py
import os
import joblib
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, accuracy_score
from src.features.feature_engineering import create_features
from src.api.fetch_matches import load_matches_api
from src.preprocess.preprocess import load_data_preprocessed
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

MODEL_PATH = "models/catboost_model.pkl"
DATA_PATH = "data/processed/historico_jogos.csv"


def retrain_model():
    print("🔁 Iniciando retreinamento do modelo...")

    df_raw, df_preprocess = load_data_preprocessed()

    # 3️⃣ Recriar features
    X, y = create_features(df_raw, df_preprocess, is_train=True)

    # 4️⃣ Divisão treino/teste
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # 5️⃣ Treinar novo modelo
    model_new = CatBoostClassifier(iterations=217, depth=7, learning_rate=0.23408577717468462)

    model_new.fit(X_train, y_train)

    y_pred = model_new.predict(X_test)
    y_pred_proba = model_new.predict_proba(X_test)

    acc = accuracy_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)

    report = classification_report(y_test, y_pred, digits=3)

    print("\n📊 **Métricas do Modelo**")
    print(f"Acurácia: {acc:.3f}")
    print("\nMatriz de Confusão:")
    print(cm)
    print("\nRelatório de Classificação:")
    print(report)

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
        print("✅ Novo modelo salvo.")
    else:
        print("⚠️ Novo modelo teve performance inferior. Mantendo modelo antigo.")

    print("🏁 Retreinamento concluído.")


if __name__ == "__main__":
    retrain_model()
