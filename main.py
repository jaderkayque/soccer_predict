from preprocessing import Preprocess

if __name__ == '__main__':
    verbose = True
    data = Preprocess(verbose=verbose)

    # Visualizações
    print(data)
    print(len(data))