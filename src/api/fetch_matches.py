import requests
import json
import ast
import pandas as pd


def load_matches_api(years:list):
  API_KEY = "17d2329a13c144d09d91cd72312a107b"
  COMP_ID = 2013  # Série A

  headers = {
      "X-Auth-Token": API_KEY
  }

  mapping = {
      'América-MG': 'América (MG)',
      'América-RN': 'América (RN)',
      'AMÉRICA-RN': 'América (RN)',
      'Athletico-PR': 'Paranense',
      'Atlético-GO': 'AC Goianiense',
      'Atlético-MG': 'Mineiro',
      'Atlético-PR': 'Paranense',
      'ATLÉTICO-PR': 'Paranense',
      'Avaí': 'Avaí',
      'Bahia': 'Bahia',
      'Barueri': 'Barueri',
      'Botafogo': 'Botafogo',
      'Bragantino': 'Bragantino',
      'Brasiliense': 'Brasiliense',
      'Ceará': 'Ceará',
      'Ceará SC': 'Ceará',
      'Chapecoense': 'Chapecoense',
      'Corinthians': 'Corinthians',
      'CORINTHIANS': 'Corinthians',
      'Coritiba': 'Coritiba',
      'Criciúma': 'Criciúma',
      'Cruzeiro': 'Cruzeiro',
      'CRUZEIRO': 'Cruzeiro',
      'CSA': 'CSA',
      'Cuiabá': 'Cuiabá EC',
      'EC Vitória': 'Vitória',
      'Figueirense': 'Figueirense',
      'Flamengo': 'Flamengo',
      'FLAMENGO': 'Flamengo',
      'Fluminense': 'Fluminense',
      'FLUMINENSE': 'Fluminense',
      'Fortaleza': 'Fortaleza',
      'Goiás': 'Goiás',
      'GOIÁS': 'Goiás',
      'Grêmio': 'Grêmio',
      'GRÊMIO': 'Grêmio',
      'Grêmio Prudente': 'Grêmio Prudente',
      'Guarani': 'Guarani',
      'GUARANI': 'Guarani',
      'Internacional': 'Internacional',
      'Ipatinga': 'Ipatinga',
      'Joinville': 'Joinville',
      'Juventude': 'Juventude',
      'Náutico': 'Náutico',
      'Palmeiras': 'Palmeiras',
      'PALMEIRAS': 'Palmeiras',
      'Paraná': 'Paraná',
      'Paysandu': 'Paysandu',
      'PAYSANDU': 'Paysandu',
      'Ponte Preta': 'Ponte Preta',
      'Portuguesa': 'Portuguesa',
      'Santa Cruz': 'Santa Cruz',
      'Santo André': 'Santo André',
      'Santos': 'Santos',
      'SANTOS': 'Santos',
      'São Caetano': 'São Caetano',
      'São Paulo': 'São Paulo',
      'SÃO PAULO': 'São Paulo',
      'Sport': 'Recife',
      'Sport Recife': 'Recife',
      'Vasco': 'Vasco da Gama',
      'VASCO': 'Vasco da Gama',
      'Vasco da Gama': 'Vasco da Gama',
      'Vitória': 'Vitória'
  }

  mapping_rodada = {
      '1ª Rodada': 1,
      '2ª Rodada': 2,
      '4ª Rodada': 3,
      '3ª Rodada': 4,
      '5ª Rodada': 5,
      '6ª Rodada': 6,
      '7ª Rodada': 7,
      '8ª Rodada': 8,
      '9ª Rodada': 9,
      '10ª Rodada': 10,
      '11ª Rodada': 11,
      '12ª Rodada': 12,
      '13ª Rodada': 13,
      '14ª Rodada': 14,
      '15ª Rodada': 15,
      '16ª Rodada': 16,
      '17ª Rodada': 17,
      '18ª Rodada': 18,
      '19ª Rodada': 19,
      '20ª Rodada': 20,
      '21ª Rodada': 21,
      '22ª Rodada': 22,
      '23ª Rodada': 23,
      '24ª Rodada': 24,
      '25ª Rodada': 25,
      '26ª Rodada': 26,
      '27ª Rodada': 27,
      '28ª Rodada': 28,
      '29ª Rodada': 29,
      '30ª Rodada': 30,
      '31ª Rodada': 31,
      '32ª Rodada': 32,
      '33ª Rodada': 33,
      '34ª Rodada': 34,
      '35ª Rodada': 35,
      '36ª Rodada': 36,
      '37ª Rodada': 37,
      '38ª Rodada': 38,
      '39ª Rodada': 39,
      '40ª Rodada': 40,
      '41ª Rodada': 41,
      '42ª Rodada': 42,
      '43ª Rodada': 43,
      '44ª Rodada': 44,
      '45ª Rodada': 45,
      '46ª Rodada': 46,
      '1': 1,
      '2': 2,
      '3': 3,
      '4': 4,
      '5': 5,
      '6': 6,
      '7': 7,
      '8': 8,
      '9': 9,
      '11': 10,
      '10': 11,
      '12': 12,
      '14': 14,
      '13': 13,
      '15': 15,
      '16': 16,
      '17': 17,
      '18': 18,
      '19': 19,
      '20': 20,
      '21': 21,
      '22': 22,
      '23': 23,
      '24': 24,
      '25': 25,
      '26': 26,
      '27': 27,
      '28': 28,
      '29': 29,
      '30': 30,
      '31': 31,
      '32': 32,
      '33': 33,
      '34': 34,
      '35': 35,
      '36': 36,
      '37': 37,
      '38': 38
  }

  df_api = pd.DataFrame()
  for ano in years:
    url_matches = f"https://api.football-data.org/v4/competitions/{COMP_ID}/matches?season={ano}"

    resp_matches = requests.get(url_matches, headers=headers)
    matches = resp_matches.json()

    result = matches.get("matches", [])
    df = pd.json_normalize(result, sep="_")
    df_api = pd.concat([df_api, df],
                            axis = 0)
    
  df_api['data'] = pd.to_datetime(pd.to_datetime(df_api['utcDate']).dt.date)
  df_api['hora'] = pd.to_datetime(df_api['utcDate']).dt.strftime("%H:%M")

  df_api['score_halfTime_home'] = df_api['score_halfTime_home'].astype("Int64")
  df_api['score_halfTime_away'] = df_api['score_halfTime_away'].astype("Int64")
  df_api['score_fullTime_home'] = df_api['score_fullTime_home'].astype("Int64")
  df_api['score_fullTime_away'] = df_api['score_fullTime_away'].astype("Int64")

  df_api['mandante'] = df_api['homeTeam_shortName']
  df_api['visitante'] = df_api['awayTeam_shortName']

  df_api['Placar 1º Tempo'] = df_api['score_halfTime_home'].astype(str) + ' x ' + df_api['score_halfTime_away'].astype(str)
  df_api['Placar Final'] = df_api['score_fullTime_home'].astype(str) + ' x ' + df_api['score_fullTime_away'].astype(str)

  df_api['mandante_half'] = df_api['score_halfTime_home']
  df_api['visitante_half'] = df_api['score_halfTime_away']

  df_api['mandante_full'] = df_api['score_fullTime_home']
  df_api['visitante_full'] = df_api['score_fullTime_away']

  df_api['ano'] = df_api['data'].dt.year

  df_api['rodada'] = df_api['matchday']
  return df_api