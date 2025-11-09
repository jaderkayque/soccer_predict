from datetime import datetime
import base64
import matplotlib.pyplot as plt
import pandas as pd, numpy as np
from sklearn.metrics import roc_curve, auc
from catboost import Pool
import seaborn as sns
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

def to_b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


def create_report(fi_df, acc, auc_values, ks_values, report_path, confusion_path, roc_path, ks_path, fi_path,
                  timestamp):
    now = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    html = f"""
    <html>
    <head>
        <meta charset="utf-8">
        <title>Relatório de Treinamento - CatBoost ({timestamp})</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <div class="container mt-4 mb-5">
            <h2 class="text-center mb-4">📘 Relatório de Treinamento - CatBoost</h2>
            <p><b>Data:</b> {now}</p>
            <p><b>Acurácia:</b> {acc:.3f}</p>
            <h5 class="mt-4">🔹 AUC por Classe</h5>
            <ul>
                {''.join([f'<li>Classe {k}: AUC = {v:.3f}</li>' for k, v in auc_values.items()])}
            </ul>
            <h5 class="mt-4">🔹 KS por Classe</h5>
            <ul>
                {''.join([f'<li>Classe {k}: KS = {v:.3f}</li>' for k, v in ks_values.items()])}
            </ul>
    
            <h4 class="mt-4">Matriz de Confusão</h4>
            <img src="data:image/png;base64,{to_b64(confusion_path)}" class="img-fluid rounded shadow">
    
            <h4 class="mt-5">Curvas ROC</h4>
            <img src="data:image/png;base64,{to_b64(roc_path)}" class="img-fluid rounded shadow">
    
            <h4 class="mt-5">Curvas KS</h4>
            <img src="data:image/png;base64,{to_b64(ks_path)}" class="img-fluid rounded shadow">
    
            <h4 class="mt-5">Importância das Features</h4>
            <img src="data:image/png;base64,{to_b64(fi_path)}" class="img-fluid rounded shadow">
    
            <h5 class="mt-5 text-secondary">Top 10 Features:</h5>
            {fi_df.head(10).to_html(classes="table table-bordered table-sm", index=False, float_format="%.3f")}
    
            <p class="mt-4 text-muted small">Gerado automaticamente pelo pipeline de treinamento.</p>
        </div>
    </body>
    </html>
    """
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"📄 Relatório salvo: {report_path}")
    print("✅ Treinamento concluído com AUC e KS incluídos.")


def calculate_curve_roc(class_labels, y_test, y_pred_proba, roc_path):
    # 🔹 10. Curva ROC e cálculo de AUC
    plt.figure(figsize=(8, 6))
    auc_values = {}

    for i, label in enumerate(class_labels):
        fpr, tpr, _ = roc_curve((y_test == label).astype(int), y_pred_proba[:, i])
        roc_auc = auc(fpr, tpr)
        auc_values[label] = roc_auc
        plt.plot(fpr, tpr, lw=2, label=f"Classe {label} (AUC = {roc_auc:.3f})")

    plt.plot([0, 1], [0, 1], 'k--', lw=1)
    plt.xlabel("Falso Positivo (1 - Especificidade)")
    plt.ylabel("Verdadeiro Positivo (Sensibilidade)")
    plt.title("Curvas ROC (One-vs-Rest)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(roc_path, dpi=150)
    plt.close()
    return auc_values


def calculate_curve_ks(class_labels, y_test, y_pred_proba, ks_path):
    # 🔹 11. Curva KS
    plt.figure(figsize=(8, 6))
    ks_values = {}

    for i, label in enumerate(class_labels):
        score = y_pred_proba[:, i]
        fpr, tpr, _ = roc_curve((y_test == label).astype(int), score)
        plt.plot(_[1:], tpr[1:], label=f"Classe {label}")
        ks_val = ks_statistic(y_test, score, label)
        ks_values[label] = ks_val

    plt.title("Curva KS (One-vs-Rest)")
    plt.xlabel("Percentil da Amostra")
    plt.ylabel("Taxa Acumulada")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ks_path, dpi=150)
    plt.close()
    return ks_values


def ks_statistic(y_true, y_proba, label):
    """Calcula a estatística KS para uma classe binária (one-vs-rest)."""
    df = pd.DataFrame({'y_true': (y_true == label).astype(int), 'score': y_proba})
    df = df.sort_values(by='score', ascending=False)
    df['cum_event'] = np.cumsum(df['y_true']) / df['y_true'].sum()
    df['cum_non_event'] = np.cumsum(1 - df['y_true']) / (1 - df['y_true']).sum()
    df['diff'] = np.abs(df['cum_event'] - df['cum_non_event'])
    return df['diff'].max()


def calculate_feature_importance(model, X_train, y_train, fi_path):
    # 🔹 8. Importância das features
    feature_importance = model.get_feature_importance(Pool(X_train, label=y_train))
    feature_names = X_train.columns

    fi_df = pd.DataFrame({
        'Feature': feature_names,
        'Importance': feature_importance
    }).sort_values(by='Importance', ascending=False)

    plt.figure(figsize=(8, 6))
    sns.barplot(x='Importance', y='Feature', data=fi_df.head(15))
    plt.title("Top 15 Features mais importantes - CatBoost")
    plt.tight_layout()
    plt.savefig(fi_path, dpi=150)
    plt.show()
    plt.close()
    print("📊 Importância das features salva em 'models/feature_importance.png'")
    return fi_df

def calculate_matriz_confusao(y_test, y, y_pred, confusion_path):
    cm = confusion_matrix(y_test, y_pred)
    # 🔹 7. Plotar matriz de confusão
    plt.figure(figsize=(7, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=sorted(y.unique()),
                yticklabels=sorted(y.unique()))
    plt.xlabel("Previsto")
    plt.ylabel("Verdadeiro")
    plt.title("Matriz de Confusão - CatBoost")
    plt.tight_layout()
    plt.savefig(confusion_path, dpi=150)
    plt.show()
    plt.close()
    print("📉 Matriz de confusão salva em 'models/confusion_matrix.png'")