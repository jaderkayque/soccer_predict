# tests/test_model_training.py
import os
import joblib
import pandas as pd
from catboost import CatBoostClassifier
from src.features.feature_engineering import create_features

def test_training_and_prediction(tmp_path):
    df = pd.DataFrame({
        "team_home": ["A", "B", "C", "A", "B"],
        "team_away": ["B", "A", "A", "C", "C"],
        "goals_home": [2, 1, 3, 0, 2],
        "goals_away": [1, 2, 0, 1, 1],
        "resultado": [1, 2, 1, 3, 1]
    })

    X, y = create_features(df)
    model = CatBoostClassifier(iterations=10, verbose=False)
    model.fit(X, y)

    preds = model.predict(X)
    assert len(preds) == len(y)

    model_path = tmp_path / "model.pkl"
    joblib.dump(model, model_path)
    assert os.path.exists(model_path)
