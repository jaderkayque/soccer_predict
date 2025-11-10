# src/pythonanywhere/send_predictions.py
import requests
import json

def update_site(url: str, dados: list, token: str = None):
    """
    Envia um JSON para a rota /update_csv do servidor Flask.

    Parâmetros:
        url (str): URL completa da rota /update_csv
        dados (list): Lista de dicionários (linhas do CSV)
        token (str, opcional): Token de autenticação, se necessário

    Retorna:
        dict: Resposta do servidor
    """
    try:
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        response = requests.post(url, json=dados, headers=headers, verify=False)

        # Tenta decodificar a resposta JSON
        try:
            return response.json()
        except json.JSONDecodeError:
            return {"status": response.status_code, "text": response.text}

    except Exception as e:
        return {"error": str(e)}

