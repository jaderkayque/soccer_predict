# tests/test_feature_engineering.py
import pandas as pd
from src.features.feature_engineering import create_features

def test_create_features():
    df = pd.DataFrame({
        "team_home": ["A", "B", "A", "B", "A"],
        "team_away": ["B", "A", "B", "A", "B"],
        "goals_home": [1, 0, 2, 1, 3],
        "goals_away": [0, 1, 1, 2, 1],
        "resultado": [1, 2, 1, 3, 1]
    })

    X, y = create_features(df)
    expected_cols = ["avg_goals_home", "avg_goals_away", "goal_diff"]

    assert all(col in X.columns for col in expected_cols)
    assert not X.isna().any().any()
    assert y.isin([1, 2, 3]).all()
