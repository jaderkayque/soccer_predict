# src/features/feature_engineering.py
from typing import Tuple, Any

import duckdb
import pandas as pd
import numpy as np
import math


def create_features(matches_df: pd.DataFrame, empilhada_df: pd.DataFrame, sql_path="src/features/pre_process.sql",
                    is_train=True) -> \
        tuple[Any, Any]:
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
    print("🔍 Colunas retornadas pelo SQL:", df_result.columns.tolist())
    # df_result.to_csv('teste_sql.csv', decimal=',', sep=';')
    print(f"✅ Pré-processamento concluído. {len(df_result)} registros retornados.")
    con.close()

    # df_result = df_result[['ID', 'ano', 'rodada', 'mandante', 'visitante', 'mandante_half', 'visitante_half', 'mandante_full',
    #          'visitante_full']]

    df_result = create_topo_meio_fim(df_result)

    y = df_result['y']
    X = df_result.drop(
        columns=['y', 'ano', 'rodada', 'status', 'mandante', 'visitante', 'mandante_half',
                 'visitante_half', 'mandante_full', 'visitante_full', 'ID', 'resultado_mandante', 'time',
                 "pontos_mandante", "pontos_visitante", "vitorias_mandante", "vitorias_visitante", "saldo_mandante", "saldo_visitante"])
    return X, y

def create_topo_meio_fim(df):
    df = df.copy()

    # Ordena por campeonato e data
    df = df.sort_values(['ano', 'ID']).reset_index(drop=True)

    df = df.dropna(subset=['mandante_full'])

    # Resultado do mandante
    df['resultado_mandante'] = np.where(
        df['mandante_full'] > df['visitante_full'], 'V',
        np.where(df['mandante_full'] < df['visitante_full'], 'D', 'E')
    )

    # Pontos e estatísticas
    df['pontos_mandante'] = df['resultado_mandante'].map({'V': 3, 'E': 1, 'D': 0})
    df['pontos_visitante'] = df['resultado_mandante'].map({'V': 0, 'E': 1, 'D': 3})
    df['vitorias_mandante'] = (df['resultado_mandante'] == 'V').astype(int)
    df['vitorias_visitante'] = (df['resultado_mandante'] == 'D').astype(int)
    df['mandante_full'] = pd.to_numeric(df['mandante_full'], errors='coerce')
    df['visitante_full'] = pd.to_numeric(df['visitante_full'], errors='coerce')
    df['saldo_mandante'] = df['mandante_full'] - df['visitante_full']
    df['saldo_visitante'] = -df['saldo_mandante']
    df['y'] = df['resultado_mandante'].map({'V': 2, 'E': 1, 'D': 0})

    # Colunas de grupos
    df['grupo_vig_mandante'] = np.nan
    df['grupo_vig_visitante'] = np.nan

    # Processa cada campeonato (ano)
    for ano, g_ano in df.groupby('ano', sort=True):
        idxs = g_ano.index.tolist()
        teams = pd.unique(g_ano[['mandante', 'visitante']].values.ravel())

        # Inicializa a classificação
        standings = {t: {'pontos': 0, 'vitorias': 0, 'saldo': 0} for t in teams}
        nteams = len(teams)
        top_thr = math.ceil(nteams / 3)
        mid_thr = math.ceil(2 * nteams / 3)

        for idx in idxs:
            row = df.loc[idx]
            home = row['mandante']
            away = row['visitante']

            # Monta a tabela atual antes do jogo
            table = pd.DataFrame([
                (t, standings[t]['pontos'], standings[t]['vitorias'], standings[t]['saldo'])
                for t in teams
            ], columns=['time', 'pontos', 'vitorias', 'saldo'])

            table = table.sort_values(
                by=['pontos', 'vitorias', 'saldo'],
                ascending=[False, False, False]
            ).reset_index(drop=True)
            table['posicao'] = table.index + 1

            def pos_to_group(pos):
                if pos <= top_thr:
                    return 2
                elif pos <= mid_thr:
                    return 1
                else:
                    return 0

            table['grupo'] = table['posicao'].apply(pos_to_group)

            # Atribui o grupo vigente (antes do jogo)
            df.at[idx, 'grupo_vig_mandante'] = int(table.loc[table['time'] == home, 'grupo'].values[0])
            df.at[idx, 'grupo_vig_visitante'] = int(table.loc[table['time'] == away, 'grupo'].values[0])

            # Atualiza classificação após o jogo
            gh = row['mandante_full']
            ga = row['visitante_full']

            if pd.isna(gh) or pd.isna(ga):
                continue

            if gh > ga:
                standings[home]['pontos'] += 3
                standings[home]['vitorias'] += 1
            elif gh == ga:
                standings[home]['pontos'] += 1
                standings[away]['pontos'] += 1
            else:
                standings[away]['pontos'] += 3
                standings[away]['vitorias'] += 1

            standings[home]['saldo'] += (gh - ga)
            standings[away]['saldo'] += (ga - gh)

    return df
