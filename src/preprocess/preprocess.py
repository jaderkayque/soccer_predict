from typing import Tuple, Any

import pandas as pd
import numpy as np
import duckdb
from pandas import DataFrame

from src.api.fetch_matches import load_matches_api, mapping, mapping_rodada
from src.api.read_json_data import DataHandling, concat

mapping_rg = {
    'América (MG)': 'Sudeste',
    'América (RN)': 'Nordeste',
    'Paranense': 'Sul',
    'AC Goianiense': 'Centro-Oeste',
    'Mineiro': 'Sudeste',
    'Avaí': 'Sul',
    'Bahia': 'Nordeste',
    'Barueri': 'Sudeste',
    'Botafogo': 'Sudeste',
    'Bragantino': 'Sudeste',
    'Brasiliense': 'Centro-Oeste',
    'Ceará': 'Nordeste',
    'Chapecoense': 'Sul',
    'Corinthians': 'Sudeste',
    'Coritiba': 'Sul',
    'Criciúma': 'Sul',
    'Cruzeiro': 'Sudeste',
    'CSA': 'Nordeste',
    'Cuiabá EC': 'Centro-Oeste',
    'Figueirense': 'Sul',
    'Flamengo': 'Sudeste',
    'Fluminense': 'Sudeste',
    'Fortaleza': 'Nordeste',
    'Goiás': 'Centro-Oeste',
    'Grêmio': 'Sul',
    'Grêmio Prudente': 'Sudeste',
    'Guarani': 'Sudeste',
    'Internacional': 'Sul',
    'Ipatinga': 'Sudeste',
    'Joinville': 'Sul',
    'Juventude': 'Sul',
    'Náutico': 'Nordeste',
    'Palmeiras': 'Sudeste',
    'Paraná': 'Sul',
    'Paysandu': 'Norte',
    'Ponte Preta': 'Sudeste',
    'Portuguesa': 'Sudeste',
    'Santa Cruz': 'Nordeste',
    'Santo André': 'Sudeste',
    'Santos': 'Sudeste',
    'São Caetano': 'Sudeste',
    'São Paulo': 'Sudeste',
    'Recife': 'Nordeste',
    'Vasco da Gama': 'Sudeste',
    'Vitória': 'Nordeste'
}


def preprocess(df: pd.DataFrame, is_train=True) -> tuple[DataFrame | Any, DataFrame]:
    """Pré-processa o dataset de partidas finalizadas com checagem de tipos."""

    if is_train:
        df = df.loc[df['status'] == 'FINISHED'].copy()

    # 🔹 Normaliza coluna 'hora' (remove espaços e valores nulos)
    df['hora'] = df['hora'].astype(str).str.strip()
    df['hora'] = df['hora'].replace(['nan', 'None', 'NULL', 'NaN', ''], np.nan)

    # 🔹 Converte para datetime
    df['hora'] = pd.to_datetime(df['hora'], format='%H:%M', errors='coerce', infer_datetime_format=True)

    # 🔹 Garante tipo datetime antes de usar .dt
    if not np.issubdtype(df['hora'].dtype, np.datetime64):
        raise TypeError("Coluna 'hora' não está em formato datetime. Verifique o conteúdo de df['hora'].")

    # 🔹 Flags de período do dia
    df['manha'] = df['hora'].dt.hour.apply(lambda x: 1 if pd.notnull(x) and x < 12 else 0)
    df['tarde'] = df['hora'].dt.hour.apply(lambda x: 1 if pd.notnull(x) and 12 <= x < 18 else 0)
    df.drop(columns=['hora'], inplace=True)

    # 🔹 Weekend
    if not np.issubdtype(df['data'].dtype, np.datetime64):
        df['data'] = pd.to_datetime(df['data'], errors='coerce')
    df['weekend'] = (df['data'].dt.dayofweek >= 5).astype(int)
    df.drop(columns=['data'], inplace=True)

    # 🔹 Região e one-hot
    df['regiao'] = df['mandante'].map(mapping_rg)
    df['N'] = (df['regiao'] == 'Norte').astype(int)
    df['NE'] = (df['regiao'] == 'Nordeste').astype(int)
    df['CO'] = (df['regiao'] == 'Centro-Oeste').astype(int)
    df['SE'] = (df['regiao'] == 'Sudeste').astype(int)
    df.drop(columns=['regiao'], inplace=True)


    # 🔹 Resultado (y)
    if not is_train:
        df.loc[df['status'] != 'FINISHED', 'mandante_full'] = 0
        df.loc[df['status'] != 'FINISHED', 'visitante_full'] = 0

    df['saldo'] = df['mandante_full'] - df['visitante_full']

    df['y'] = np.select(
        [df['saldo'] > 0, df['saldo'] == 0, df['saldo'] < 0],
        [3, 2, 1],
        default=0
    )
    df.drop(columns=['saldo'], inplace=True)

    # 🔹 Monta DataFrame empilhado
    df['time'] = df['mandante']
    df_compl = df.copy()
    df_compl['time'] = df_compl['visitante']
    df_backtest = pd.concat([df, df_compl], axis=0, ignore_index=True)

    return df, df_backtest


def load_data_preprocessed():
    df_api = load_matches_api([2023, 2024, 2025])

    # 🔹 1.2. Ler e consolidar todos os arquivos JSON com dados históricos
    dh = DataHandling(verbose=True)
    df_raw = dh.data
    df_raw = concat(df_raw, df_api, mapping, mapping_rodada)
    df_raw = df_raw.reset_index(drop=True)
    df_raw['ID'] = df_raw.index + 1

    df_raw, df_preprocess = preprocess(df_raw, is_train=False)
    df_preprocess = df_preprocess.reset_index(drop=True)
    df_preprocess['ID'] = df_preprocess.index + 1

    return df_raw, df_preprocess
