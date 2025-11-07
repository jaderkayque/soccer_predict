from datahandling.datahandling import DataHandling
from preprocessing.preprocess import Preprocess
import pandas as pd


pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

if __name__ == '__main__':
    verbose = True
    #dados = DataHandling(verbose=verbose)
    dataset = pd.read_csv('dataset.csv', sep=';', decimal=',', encoding='latin-1')
    feature_eng = pd.read_csv('feature_engineering.csv', sep=';', decimal=',', encoding='utf-8-sig')

    print(feature_eng)
    data_processed = Preprocess(dataset, verbose=verbose)

    #data_processed.df = data_processed.df[['ID', 'grupo_vig_mandante', 'grupo_vig_visitante']]
    print(data_processed.df)
    resultado = pd.merge(feature_eng, data_processed.df, on='ID', how='outer')
    print(resultado)
    resultado.to_csv('resultado_com_anos.csv', sep=";", decimal=",", encoding='latin-1')
