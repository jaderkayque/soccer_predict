# tests/test_data_handling.py
import pandas as pd
from src.api.read_json_data import DataHandling

def test_data_loading(tmp_path):
    # cria arquivo JSON de exemplo
    file_path = tmp_path / "data-2024.json"
    sample_json = {
        "Rodada 1": [{
            "date": "10/01",
            "hour": "18:00",
            "clubs": {"home": "Time A", "away": "Time B"},
            "goals": {"home": 2, "away": 1},
            "stadium": "Arena Teste"
        }]
    }
    file_path.write_text(str(sample_json).replace("'", '"'))

    # cria pasta temporária de dados
    data_folder = tmp_path / "data" / "raw"
    data_folder.mkdir(parents=True)
    (data_folder / "data-2024.json").write_text(file_path.read_text())

    # executa a leitura
    dh = DataHandling(verbose=False)
    df = dh.data

    assert isinstance(df, pd.DataFrame)
    assert "Mandante" in df.columns
    assert df["Data"].dtype == "datetime64[ns]"
