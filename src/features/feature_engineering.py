# src/features/feature_engineering.py
def create_features(df, is_train=True):
    # Exemplo: média móvel de gols, saldo de gols, aproveitamento recente
    df["avg_goals_home"] = df.groupby("team_home")["goals_home"].transform(lambda x: x.rolling(5, min_periods=1).mean())
    df["avg_goals_away"] = df.groupby("team_away")["goals_away"].transform(lambda x: x.rolling(5, min_periods=1).mean())
    df["goal_diff"] = df["avg_goals_home"] - df["avg_goals_away"]
    
    features = ["avg_goals_home", "avg_goals_away", "goal_diff"]
    target = "resultado" if is_train else None
    return df[features], df[target] if is_train else (df[features], None)
