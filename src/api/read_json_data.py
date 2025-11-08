# src/api/read_json_data.py
import json
import os
import pandas as pd
import datetime

pd.set_option("display.max_columns", None)


def concat(df, df_api, mapping, mapping_rodada):
    df['data'] = pd.to_datetime(df['Data'])
    df['hora'] = df['Hora'].fillna('-')

    df['mandante'] = df['Mandante'].map(mapping)
    df['visitante'] = df['Visitante'].map(mapping)

    df['Gols_Mandante'] = pd.to_numeric(df['Gols_Mandante'], errors='coerce')
    df['Gols_Visitante'] = pd.to_numeric(df['Gols_Visitante'], errors='coerce')

    df['mandante_full'] = df['Gols_Mandante'].astype("Int64")
    df['visitante_full'] = df['Gols_Visitante'].astype("Int64")

    df['Placar Final'] = df['mandante_full'].astype(str) + ' x ' + df['visitante_full'].astype(str)

    df['status'] = 'FINISHED'

    df['Rodada'] = df['Rodada'].astype(str)
    df['rodada'] = df['Rodada'].map(mapping_rodada)

    df_complete = pd.concat([df[(df['data'].dt.year != 2023)], df_api],
                            axis=0)
    df_complete = df_complete[['ano', 'data', 'hora', 'rodada', 'status', 'mandante', 'visitante',
                               'mandante_half', 'visitante_half', 'mandante_full', 'visitante_full']]
    return df_complete


def read_json(file_path):
    try:
        year_parsed = int(file_path.replace('.json', '').split('-')[1])
        with open(file_path, "r", encoding="utf-8") as f:
            df = json.load(f)

        matches = []
        for rodada, jogos in df.items():
            for jogo in jogos:
                matches.append({
                    "ano": year_parsed,
                    "Rodada": rodada,
                    "Data": jogo.get("date", ""),
                    "Hora": jogo.get("hour", ""),
                    "Mandante": jogo["clubs"].get("home", "").strip(),
                    "Visitante": jogo["clubs"].get("away", "").strip(),
                    "Gols_Mandante": jogo["goals"].get("home", ""),
                    "Gols_Visitante": jogo["goals"].get("away", ""),
                    "Estádio": jogo.get("stadium", "").strip(),
                    "Técnico_Mandante": jogo.get("coach", {}).get("home", ""),
                    "Técnico_Visitante": jogo.get("coach", {}).get("away", ""),
                    "Formação_Mandante": jogo.get("formation", {}).get("home", ""),
                    "Formação_Visitante": jogo.get("formation", {}).get("away", "")
                })

        return pd.DataFrame(matches)
    except Exception:
        return None


class DataHandling:
    def __init__(self, verbose=False):
        self.verbose = verbose
        files = os.listdir("data/raw")
        self.data = pd.DataFrame()

        for file in files:
            if not file.endswith(".json"):
                continue
            path = f"data/raw/{file}"
            if self.verbose:
                print(f"📂 Lendo {path}...")
            df = read_json(path)
            if df is not None:
                self.data = pd.concat([self.data, df])

        # Ajustar formato da data
        self.data['Data'] = self.data.apply(self.ajustar_data, axis=1)

        # Salvar consolidado para reutilização
        os.makedirs("data/processed", exist_ok=True)
        self.data.to_csv("data/processed/historico_jogos.csv", index=False)
        if self.verbose:
            print("💾 Dados consolidados salvos em data/processed/historico_jogos.csv")

    def ajustar_data(self, row):
        dt = row['Data']
        ano = row['ano']
        if len(dt.split('/')) == 2:
            dt = f"{dt}/{ano}"
        return pd.to_datetime(dt, dayfirst=True, errors='coerce')
    
    def __repr__(self):
        return self.data.__repr__()

    def __len__(self):
        return len(self.data)

    def __iter__(self):
        return self.data.iterrows()


