# src/features/feature_engineering.py
import duckdb
import pandas as pd

def create_features(matches_df: pd.DataFrame, empilhada_df: pd.DataFrame, sql_path="src/features/pre_process.sql", is_train=True) -> pd.DataFrame:
    """
    Executa o SQL de feature engineering (pre_process.sql) sobre DataFrames Pandas usando DuckDB.

    Parâmetros:
    -----------
    matches_df : pd.DataFrame
        DataFrame principal de partidas (colunas: ID, ano, mandante, visitante, etc.)
    empilhada_df : pd.DataFrame
        DataFrame histórico empilhado (colunas: ID, ano, time, mandante_full, visitante_full, y, etc.)
    sql_path : str
        Caminho para o arquivo SQL (padrão: src/features/pre_process.sql)

    Retorno:
    --------
    pd.DataFrame com as features calculadas.
    """

    # Carregar SQL
    with open(sql_path, "r", encoding="utf-8") as f:
        sql_code = f.read()

    # Criar conexão DuckDB (in-memory)
    con = duckdb.connect(database=":memory:")

    # Registrar DataFrames como tabelas temporárias
    con.register("matches", matches_df)
    con.register("empilhada", empilhada_df)

    # Executar o SQL
    print("🚀 Executando pré-processamento SQL...")
    df_result = con.execute(sql_code).df()

    print(f"✅ Pré-processamento concluído. {len(df_result)} registros retornados.")
    con.close()

    return df_result
