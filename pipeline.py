# pipeline.py
import logging
from datetime import datetime

from src.model.train import train_model
from src.model.predict import predict_future_matches
from src.model.retrain import retrain_model

# === Configuração de logs ===
logging.basicConfig(
    filename=f"logs/pipeline_{datetime.now().strftime('%Y%m%d')}.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

def run_pipeline(train=False, predict=False, retrain=False):
    logging.info("🚀 Iniciando pipeline de previsão de futebol")

    if train:
        try:
            logging.info("Iniciando etapa de treinamento inicial...")
            train_model()
            logging.info("✅ Treinamento concluído com sucesso.")
        except Exception as e:
            logging.exception(f"❌ Erro no treinamento: {e}")

    if predict:
        try:
            logging.info("Iniciando etapa de predição de novos jogos...")
            predict_future_matches()
            logging.info("✅ Predições concluídas e enviadas ao Looker.")
        except Exception as e:
            logging.exception(f"❌ Erro na predição: {e}")

    if retrain:
        try:
            logging.info("Iniciando etapa de retreinamento com novos resultados...")
            retrain_model()
            logging.info("✅ Retreinamento concluído com sucesso.")
        except Exception as e:
            logging.exception(f"❌ Erro no retreinamento: {e}")

    logging.info("🏁 Pipeline finalizado.")


if __name__ == "__main__":
    # Ajuste aqui conforme o agendamento desejado
    run_pipeline(
        train=True,     # Rodar apenas na primeira execução
        predict=False,    # Diariamente: buscar jogos futuros e prever
        retrain=False     # Semanalmente: retreinar com novos resultados
    )
