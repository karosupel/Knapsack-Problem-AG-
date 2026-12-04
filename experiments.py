import main as app
import matplotlib.pyplot as plt
from pathlib import Path

def DrawChart(results, datasetName, optimum):

    plt.figure(figsize=(10, 6))

    for label, fitness_history in results.items():

        plt.plot(
            range(len(fitness_history)),
            fitness_history,
            label=label
        )

    plt.axhline(
        y=optimum,
        color='red',
        linestyle='--',
        label='Known optimum'
    )

    plt.xlabel("Generation")
    plt.ylabel("Best fitness")
    plt.title(f"Genetic Algorithm - {datasetName}")

    plt.legend()
    plt.grid(True)

    plt.savefig(f"{datasetName}.png", dpi=300)
    plt.show()

def RunPredefinedConfigurations():
    global itemsData, maxWeight, numberOfItems

    filePath = input("Choose path to data file (type Q to quit): ").strip()
    if filePath.upper() == "Q":
        exit()
    try:
        loadedItems, loadedMaxWeight, loadedNumberOfItems = app.ImportDataFromFile(filePath)
    except (OSError, ValueError, IndexError) as error:
        print(f"Could not read data file: {error}")
        exit()

    if not loadedItems:
        print("No items found in the file. Please check the file format and try again.")
        exit()

    itemsData = loadedItems
    maxWeight = loadedMaxWeight
    numberOfItems = loadedNumberOfItems
    app.maxWeight = loadedMaxWeight

    optimumPath = input("Choose path to optimum file (type Q to quit): ").strip()
    if optimumPath.upper() == "Q":
        exit()
    try:
        OPTIMUM = app.ImportOptimum(optimumPath)
    except (OSError, ValueError) as error:
        print(f"Could not read optimum file: {error}")
        exit()

    results = {}

    configurations = [app.SelectionType.ROULETTE, app.SelectionType.RANKING, app.SelectionType.TOURNAMENT]

    for selection in configurations:

        knapsackAlgorithm = app.KnapsackAlgorithm(
            itemsData=itemsData,
            populationSize=300,
            numberOfGenerations=600,
            typeOfSelection=selection,
            crossoverType=app.CrossoverType.ONE_POINT,
            mutationParameter=0.05,
            crossoverParameter=0.8
        )

        bestSolution, history = knapsackAlgorithm.solve()

        label = f"Selection {selection.name}"

        results[label] = history

    DrawChart(
        results,
        datasetName=Path(filePath + "selection_types").stem,
        optimum=OPTIMUM
    )

RunPredefinedConfigurations()