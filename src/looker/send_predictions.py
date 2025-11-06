# src/looker/send_predictions.py
import sqlalchemy

def send_to_looker(df):
    engine = sqlalchemy.create_engine("postgresql://user:pwd@host/db")
    df.to_sql("predicoes_futebol", con=engine, if_exists="replace", index=False)
    print("✅ Previsões enviadas ao Looker.")
