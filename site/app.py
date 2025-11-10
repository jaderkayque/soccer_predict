from flask import Flask, render_template, request, jsonify
import pandas as pd
#from datetime import datetime

app = Flask(__name__)
import os
base_dir = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(base_dir, 'results.csv')


@app.route('/')
def index():


    # Lê o arquivo CSV
    df = pd.read_csv(CSV_PATH, sep=';', decimal=',')

    # Filtra apenas jogos não finalizados
    pending_games = df[df['status'] != 'FINISHED'].copy()

    # Ordena por rodada e index
    pending_games = pending_games.sort_values(['rodada'])

    # Separa os 4 primeiros jogos para destaque
    featured_games = pending_games.head(4).to_dict('records')
    other_games = pending_games.iloc[4:].to_dict('records')

    return render_template("home.html",
        featured_games=featured_games,
        other_games=other_games
    )


@app.route('/update_results', methods=['POST'])
def update_results():
    try:

        token = request.headers.get("Authorization")
        if token != "Bearer test":
            return jsonify({"error": "Acesso não autorizado"}), 403

        # Obtém o JSON enviado no corpo da requisição
        data = request.get_json()

        if not data:
            return jsonify({"error": "Nenhum dado JSON recebido."}), 400

        # Converte o JSON para DataFrame
        df = pd.DataFrame(data)

        # Salva no mesmo caminho do CSV (sobrescrevendo)
        df.to_csv(CSV_PATH, sep=';', index=False, decimal=',')

        return jsonify({"message": "CSV atualizado com sucesso!", "rows": len(df)}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)