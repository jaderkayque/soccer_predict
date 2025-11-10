import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, f1_score, classification_report
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from catboost import CatBoostClassifier
from sklearn.neural_network import MLPClassifier
import joblib
import warnings
warnings.filterwarnings('ignore')


# ------------------ Rede Neural Profunda em PyTorch ------------------

class DeepNet(nn.Module):
    def __init__(self, input_dim, output_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, output_dim)
        )

    def forward(self, x):
        return self.net(x)


# ------------------ Classe Principal ------------------

class FutebolBenchmarkAvancado:
    def __init__(self, path_csv):
        self.path_csv = path_csv
        self.df = None
        self.encoder = LabelEncoder()
        self.scaler = StandardScaler()
        self.results = pd.DataFrame()
        self.best_model = None
        self.best_name = None

    def load_data(self):
        """Carrega e prepara os dados"""
        self.df = pd.read_csv(self.path_csv, encoding='utf-8')

        # Cria datetime e ordena
        if 'data' in self.df.columns and 'hora' in self.df.columns:
            self.df['datetime'] = pd.to_datetime(
                self.df['data'].astype(str) + ' ' + self.df['hora'].astype(str), errors='coerce'
            )
            self.df = self.df.sort_values('datetime')

        # Alvo (resultado)
        if 'resultado' not in self.df.columns:
            raise ValueError("A base precisa conter a coluna 'resultado'")

        self.df['target'] = self.encoder.fit_transform(self.df['resultado'])

        # Seleciona features numéricas + codifica strings
        drop_cols = ['data', 'hora', 'datetime', 'resultado']
        X = self.df.drop(columns=[c for c in drop_cols if c in self.df.columns], errors='ignore')
        X = X.apply(lambda col: self.encoder.fit_transform(col) if col.dtype == 'object' else col)
        X = X.fillna(0)

        y = self.df['target']

        # Escalonamento
        X_scaled = self.scaler.fit_transform(X)
        return X_scaled, y

    def define_models(self, input_dim, n_classes):
        """Modelos candidatos"""
        return {
            "LogisticRegression": LogisticRegression(max_iter=500),
            "RandomForest": RandomForestClassifier(n_estimators=300, random_state=42),
            "GradientBoosting": GradientBoostingClassifier(),
            "XGBoost": XGBClassifier(eval_metric='mlogloss', random_state=42),
            "LightGBM": LGBMClassifier(random_state=42),
            "CatBoost": CatBoostClassifier(verbose=0, random_state=42),
            "MLP": MLPClassifier(hidden_layer_sizes=(128, 64), max_iter=600, random_state=42),
            "DeepNet": DeepNet(input_dim, n_classes)
        }

    def train_and_evaluate(self, X, y):
        """Validação cruzada temporal + comparação de modelos"""
        n_classes = len(np.unique(y))
        input_dim = X.shape[1]
        models = self.define_models(input_dim, n_classes)
        tscv = TimeSeriesSplit(n_splits=5)
        results = []

        for name, model in models.items():
            f1_scores, acc_scores = [], []
            print(f"\n⚙️ Avaliando modelo: {name}")

            for fold, (train_idx, val_idx) in enumerate(tscv.split(X)):
                X_train, X_val = X[train_idx], X[val_idx]
                y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

                # PyTorch training
                if name == "DeepNet":
                    model = DeepNet(input_dim, n_classes)
                    criterion = nn.CrossEntropyLoss()
                    optimizer = optim.Adam(model.parameters(), lr=0.001)
                    X_train_t = torch.tensor(X_train, dtype=torch.float32)
                    y_train_t = torch.tensor(y_train.values, dtype=torch.long)
                    X_val_t = torch.tensor(X_val, dtype=torch.float32)
                    y_val_t = torch.tensor(y_val.values, dtype=torch.long)

                    for epoch in range(50):
                        model.train()
                        optimizer.zero_grad()
                        outputs = model(X_train_t)
                        loss = criterion(outputs, y_train_t)
                        loss.backward()
                        optimizer.step()

                    model.eval()
                    with torch.no_grad():
                        preds = torch.argmax(model(X_val_t), dim=1).numpy()
                else:
                    model.fit(X_train, y_train)
                    preds = model.predict(X_val)

                acc = accuracy_score(y_val, preds)
                f1 = f1_score(y_val, preds, average='macro')
                f1_scores.append(f1)
                acc_scores.append(acc)

                print(f"Fold {fold+1}: acc={acc:.3f}, f1={f1:.3f}")

            results.append((name, np.mean(acc_scores), np.mean(f1_scores)))

        self.results = pd.DataFrame(results, columns=["Modelo", "Acurácia", "F1"]).sort_values("F1", ascending=False)
        self.best_name = self.results.iloc[0]["Modelo"]
        self.best_model = models[self.best_name]
        print(f"\n🏆 Melhor modelo geral: {self.best_name}")
        print(self.results)

    def save_best_model(self, path='melhor_modelo.pkl'):
        """Salva o melhor modelo (não PyTorch)"""
        if self.best_name == "DeepNet":
            torch.save(self.best_model.state_dict(), "melhor_modelo_rede.pth")
            print("💾 Rede neural salva em melhor_modelo_rede.pth")
        else:
            joblib.dump(self.best_model, path)
            print(f"💾 Modelo salvo em: {path}")


# ------------------ USO ------------------

bench = FutebolBenchmarkAvancado("resultado.csv")
X, y = bench.load_data()
bench.train_and_evaluate(X, y)
bench.save_best_model()
