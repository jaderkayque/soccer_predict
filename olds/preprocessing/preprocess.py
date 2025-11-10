import pandas as pd
import numpy as np
import math

pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)


class Preprocess:

    def __init__(self, df, verbose):
        self.df = df
        self.v = verbose
        self.df = self.create_topo_meio_fim()

    def create_topo_meio_fim(self):
        df = self.df.copy()

        # Limpeza de hora
        # df['hora'] = (
        #     df['hora']
        #     .astype(str)
        #     .str.strip()
        #     .replace({'-': None, 'nan': None, 'None': None, 'NaN': None})
        #     .fillna('00:00')
        # )

        # Coluna datetime
        # df['datetime'] = pd.to_datetime(df['data'].astype(str) + ' ' + df['hora'].astype(str), errors='coerce')

        # Ordena por campeonato e data
        df = df.sort_values(['ano', 'ID']).reset_index(drop=True)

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

        # Dummies do grupo vigente
        # df['topo_tabela_vig_casa'] = (df['grupo_vig_mandante'] == 1).astype(int)
        # df['meio_tabela_vig_casa'] = (df['grupo_vig_mandante'] == 2).astype(int)
        # df['fim_tabela_vig_casa'] = (df['grupo_vig_mandante'] == 3).astype(int)
        # df['topo_tabela_vig_fora'] = (df['grupo_vig_visitante'] == 1).astype(int)
        # df['meio_tabela_vig_fora'] = (df['grupo_vig_visitante'] == 2).astype(int)
        # df['fim_tabela_vig_fora'] = (df['grupo_vig_visitante'] == 3).astype(int)

        return df

    def create_topo_meio_fim_v2(self):
        df = self.df.copy()  # cria uma cópia de trabalho
        df['hora'] = (
            df['hora']
            .astype(str)  # garante string
            .str.strip()  # remove espaços
            .replace({'-': None, 'nan': None, 'None': None, 'NaN': None})  # remove traços e nulos
            .fillna('00:00')  # substitui por horário padrão
        )

        # cria coluna datetime para ordenar os jogos
        df['datetime'] = pd.to_datetime(df['data'].astype(str) + ' ' + df['hora'].astype(str))

        # ordena os jogos
        df = df.sort_values(['ano', 'datetime']).reset_index(drop=True)

        # 2️⃣ Definir o resultado e estatísticas básicas
        df['resultado_mandante'] = np.where(
            df['mandante_full'] > df['visitante_full'], 'V',
            np.where(df['mandante_full'] < df['visitante_full'], 'D', 'E')
        )

        df['pontos_mandante'] = df['resultado_mandante'].map({'V': 3, 'E': 1, 'D': 0})
        df['pontos_visitante'] = df['resultado_mandante'].map({'V': 0, 'E': 1, 'D': 3})

        df['vitorias_mandante'] = (df['resultado_mandante'] == 'V').astype(int)
        df['vitorias_visitante'] = (df['resultado_mandante'] == 'D').astype(int)

        df['mandante_full'] = pd.to_numeric(df['mandante_full'], errors='coerce')
        df['visitante_full'] = pd.to_numeric(df['visitante_full'], errors='coerce')

        df['saldo_mandante'] = df['mandante_full'] - df['visitante_full']
        df['saldo_visitante'] = -df['saldo_mandante']

        # 3️⃣ Transformar para formato longo (um registro por time)
        mandantes = df[
            ['ano', 'rodada', 'datetime', 'mandante', 'pontos_mandante', 'vitorias_mandante', 'saldo_mandante']].rename(
            columns={'mandante': 'time', 'pontos_mandante': 'pontos', 'vitorias_mandante': 'vitorias',
                     'saldo_mandante': 'saldo'}
        )
        visitantes = df[
            ['ano', 'rodada', 'datetime', 'visitante', 'pontos_visitante', 'vitorias_visitante', 'saldo_visitante']].rename(
            columns={'visitante': 'time', 'pontos_visitante': 'pontos', 'vitorias_visitante': 'vitorias',
                     'saldo_visitante': 'saldo'}
        )
        df_long = pd.concat([mandantes, visitantes], ignore_index=True)

        # 4️⃣ Ordenar por campeonato e tempo real
        df_long = df_long.sort_values(by=['ano', 'datetime', 'rodada'])

        # 5️⃣ Calcular acumulados
        df_long['pontos_acum'] = df_long.groupby(['ano', 'time'])['pontos'].cumsum()
        df_long['vitorias_acum'] = df_long.groupby(['ano', 'time'])['vitorias'].cumsum()
        df_long['saldo_acum'] = df_long.groupby(['ano', 'time'])['saldo'].cumsum()


        # 6️⃣ Gerar ranking dinâmico após cada jogo
        def classificar_no_tempo(sub):
            """
            Retorna o ranking dos times em cada ponto do tempo (após cada jogo).
            """
            rankings = []
            for i in range(len(sub)):
                snapshot = sub.iloc[:i]  # jogos anteriores ao atual

                # se for o primeiro jogo do campeonato, todos começam neutros
                if snapshot.empty:
                    # pegar todos os times do campeonato
                    times = sub['time'].unique()
                    ultima_situacao = pd.DataFrame({
                        'time': times,
                        'pontos_acum': 0,
                        'vitorias_acum': 0,
                        'saldo_acum': 0
                    })
                else:
                    # pega o último registro de cada time até esse momento
                    ultima_situacao = (
                        snapshot.groupby('time')[['pontos_acum', 'vitorias_acum', 'saldo_acum']]
                        .last()
                        .reset_index()
                    )

                ultima_situacao['ID'] = snapshot.iloc[i]['ID']
                ultima_situacao['ano'] = snapshot.iloc[i]['ano']

                # Ordenar conforme os critérios de desempate
                ultima_situacao = ultima_situacao.sort_values(
                    by=['pontos_acum', 'vitorias_acum', 'saldo_acum'],
                    ascending=[False, False, False]
                ).reset_index(drop=True)
                ultima_situacao['posicao'] = ultima_situacao.index + 1

                # Dividir em 3 grupos
                n = len(ultima_situacao)
                ultima_situacao['grupo'] = pd.cut(
                    ultima_situacao['posicao'],
                    bins=[0, n / 3, 2 * n / 3, n],
                    labels=[3, 2, 1],
                    include_lowest=True
                ).astype(int)
                rankings.append(ultima_situacao)
            return pd.concat(rankings, ignore_index=True)

        ranking = df_long.groupby('ano', group_keys=False).apply(classificar_no_tempo)

        # Resultado final
        ranking = ranking.sort_values(['ano', 'datetime', 'posicao']).reset_index(drop=True)
        return ranking

