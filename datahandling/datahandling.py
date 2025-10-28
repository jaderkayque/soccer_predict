import json
import os
import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option('display.width', None)


def read_json(file_path):

    try:
        year_parsed = int(file_path.replace('.json', '').split('-')[1])
        # Ler o JSON
        with open(file_path, "r", encoding="utf-8") as f:
            df = json.load(f)

        # Estrutura do JSON: rodadas → lista de partidas
        matches = []
        for rodada, jogos in df.items():
            for jogo in jogos:
                matches.append({
                    "ano": year_parsed,
                    "rodada": rodada,
                    "data": jogo.get("date", ""),
                    "hora": jogo.get("hour", ""),
                    "mandante": jogo["clubs"].get("home", "").strip(),
                    "visitante": jogo["clubs"].get("away", "").strip(),
                    "mandante_full": jogo["goals"].get("home", ""),
                    "visitante_full": jogo["goals"].get("away", ""),
                    "Estádio": jogo.get("stadium", "").strip(),
                    "Técnico_Mandante": jogo.get("coach", {}).get("home", ""),
                    "Técnico_Visitante": jogo.get("coach", {}).get("away", ""),
                    "Formação_Mandante": jogo.get("formation", {}).get("home", ""),
                    "Formação_Visitante": jogo.get("formation", {}).get("away", "")
                })

        return pd.DataFrame(matches)
    except IndexError:
        return None


def ajustar_data(row):
    dt = row['data']
    ano = row['ano']

    if len(dt.split('/')) == 2:  # data sem ano, tipo '06/12'
        if ano is not None:
            dt = f"{dt}/{ano}"  # acrescenta o ano
    # converte para datetime
    return pd.to_datetime(dt, dayfirst=True, errors='coerce')


class DataHandling(pd.DataFrame):

    def __init__(self, verbose):
        # Caminho do arquivo
        super().__init__()
        self.verbose = verbose
        files = os.listdir("././data")
        self.df = pd.DataFrame()
        for file in files:
            path = f"data/{file}"
            print(f'reading {path}') if self.verbose else None
            df = read_json(path)
            self.df = pd.concat([self.df, df])
        self.df['data'] = self.df.apply(ajustar_data, axis=1)
        self.clean_base()

    def __repr__(self):
        return self.df.__repr__()

    def __len__(self):
        return len(self.df)

    def __iter__(self):
        return self.df.iterrows()

    # Aplica a função

    def clean_base(self):

        # Colocar todos os times com os nomes em minúsculos.
        self.df['mandante'] = self.df['mandante'].str.lower()
        self.df['visitante'] = self.df['visitante'].str.lower()

