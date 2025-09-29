from datahandling.datahandling import DataHandling

if __name__ == '__main__':
    verbose = True
    data = DataHandling(verbose=verbose)

    # Visualizações
    print(data)
    print(len(data))