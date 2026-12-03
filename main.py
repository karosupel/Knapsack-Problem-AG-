from enum import Enum
import math
import random
from pathlib import Path
import matplotlib.pyplot as plt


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

numberOfItems = 0
maxWeight = 0

class SelectionType(Enum):
    ROULETTE = 1
    RANKING = 2
    TOURNAMENT = 3

class CrossoverType(Enum):
    ONE_POINT = 1
    TWO_POINT = 2

class Population():

    def __init__(self):
        self.candidates = []
        return

    def InitializeStartPopulation(self, populationSize: int, itemsData):

        for _ in range(populationSize):
            candidate = Candidate()
            
            for item in itemsData:
                if random.random() < 0.5:
                    candidate.items.append(item)

            candidate.RepairWeightConstraint()
            candidate.CalculateFitness()
            self.candidates.append(candidate)

    def AddToPopulation(self, candidate):
        self.candidates.append(candidate)

    def RemoveFromPopulation(self, candidate):
        self.candidates.remove(candidate)

    def ReturnBestFitted(self):
        bestFitted = self.candidates[0]
        for candidate in self.candidates:
            if(candidate.fitness > bestFitted.fitness):
                bestFitted = candidate
        return bestFitted
 

class Candidate():

    def __init__(self):
        self.fitness = int()
        self.items = []
        pass

    def RepairWeightConstraint(self):
        totalWeight = sum(item.weight for item in self.items)

        while totalWeight > maxWeight:
            removableItems = [item for item in self.items if item.weight > 0]
            if not removableItems:
                raise ValueError("Cannot repair candidate to fit the weight limit")

            itemToRemove = min(
                removableItems,
                key=lambda item: item.value / item.weight,
            )
            self.items.remove(itemToRemove)
            totalWeight -= itemToRemove.weight

    def CalculateFitness(self):

        totalValue = 0
        totalWeight = 0

        for item in self.items:
            totalValue += item.value
            totalWeight += item.weight
        
        if(totalWeight > maxWeight): 
            self.fitness = 0
        else:
            self.fitness = totalValue #tutaj zaimplementowac logike przypisywania wartosci na zasadzie value
        

class Selection():
    def __init__(self):
        pass

    @staticmethod
    def Selection(typeOfSelection:SelectionType, population:Population):
        match typeOfSelection:
            #roulette
            case SelectionType.ROULETTE: return Selection.RouletteSelection(population=population)
            case SelectionType.RANKING: return Selection.RankingSelection(population=population)
            case SelectionType.TOURNAMENT: return Selection.TournamentSelection(population=population)
            case _: return Selection.RouletteSelection(population=population) #default jakby ktoś nie podał parametru

    @staticmethod
    def RouletteSelection(population):
        candidates = population.candidates
        new_population = Population()
        total_fitnesses = 0

        for candidate in candidates:
            candidate.CalculateFitness()
            total_fitnesses += candidate.fitness #calculate total fitness

        if total_fitnesses == 0:
            selected = random.choices(candidates, k=len(candidates))
        else:
            weights = [candidate.fitness / total_fitnesses for candidate in candidates]
            selected = random.choices(candidates, weights=weights,k=len(candidates))

        for candidate in selected:
            new_population.AddToPopulation(candidate)

        return new_population

    @staticmethod
    def RankingSelection(population):
        candidates = population.candidates
        new_population = Population()

        sorted_candidates = sorted(candidates,key=lambda candidate: candidate.fitness,reverse=True)
        population_size = len(sorted_candidates)

        ranks = list(range(population_size, 0, -1)) #rangi tyle ile jest kandydatow od najwyzej do najmniejszej

        selected = random.choices(sorted_candidates,weights=ranks,k=population_size)

        for candidate in selected:
            new_population.AddToPopulation(candidate)

        return new_population


    @staticmethod
    def TournamentSelection(population, tournament_size=3):
        candidates = population.candidates
        new_population = Population()

        while len(new_population.candidates) < len(candidates):
            tournament_candidates = random.sample(candidates, tournament_size)
            best_candidate = max(tournament_candidates, key=lambda candidate: candidate.fitness)
            new_population.AddToPopulation(best_candidate)

        return new_population

class Crossover():
    def __init__(self):
        pass

    @staticmethod
    def CreateNewPopulation(population, population_size: int, crossoverType: CrossoverType, crossoverParameter: float,mutationParameter: float):
        parents = population.candidates
        new_population = Population()

        if population_size > 0 and not parents:
            raise ValueError("Nie można tworzyć potomstwa z pustej populacji")

        while len(new_population.candidates) < population_size:
            parent1, parent2 = random.choices(parents, k=2)

            if random.random() < crossoverParameter:
                child = Crossover.Crossover(
                    parent1, parent2, crossover_type=crossoverType
                )
            else:
                child = Candidate()
                child.items = parent1.items.copy()

            child = Crossover.Mutate(child, mutationParameter=mutationParameter)
            child.RepairWeightConstraint()
            child.CalculateFitness()
            new_population.AddToPopulation(child)

        return new_population

    @staticmethod
    def Crossover(parent1, parent2, crossover_type: CrossoverType):
        match crossover_type:
            case CrossoverType.ONE_POINT: return Crossover.CrossoverOnePoint(parent1, parent2)
            case CrossoverType.TWO_POINT: return Crossover.CrossoverTwoPoint(parent1, parent2)
            case _: return Crossover.CrossoverOnePoint(parent1, parent2) #default jakby ktoś nie podał parametru

    @staticmethod
    def CrossoverOnePoint(parent1, parent2):
        child = Candidate()
        crossover_point = random.randint(0, len(itemsData))
        child.items = [
            item for item in itemsData[:crossover_point]
            if item in parent1.items
        ] + [
            item for item in itemsData[crossover_point:]
            if item in parent2.items
        ]

        #sprawdzam tutaj czy nie ma duplikatów:
        child.items = [
            item for index, item in enumerate(child.items)
            if item not in child.items[:index]
        ]

        return child

    @staticmethod
    def CrossoverTwoPoint(parent1, parent2):
        child = Candidate()
        crossover_point1 = random.randint(0, len(itemsData) - 1)
        crossover_point2 = random.randint(crossover_point1 + 1, len(itemsData))

        child.items = [
            item for item in itemsData[:crossover_point1]
            if item in parent1.items
        ] + [
            item for item in itemsData[crossover_point1:crossover_point2]
            if item in parent2.items
        ] + [
            item for item in itemsData[crossover_point2:]
            if item in parent1.items
        ]

        #sprawdzam tutaj czy nie ma duplikatów:
        child.items = [
            item for index, item in enumerate(child.items)
            if item not in child.items[:index]
        ]

        return child

    @staticmethod
    def Mutate(child, mutationParameter=0.1):

        for item in itemsData:
            if random.random() < mutationParameter:

                if item in child.items:
                    child.items.remove(item)
                else:
                    child.items.append(item)

        return child


class KnapsackAlgorithm():

    def __init__(self, itemsData, populationSize: int, numberOfGenerations: int, typeOfSelection:SelectionType, crossoverType:CrossoverType, crossoverParameter: float,mutationParameter:float):
        self.itemsData = itemsData
        self.populationSize = populationSize
        self.numberOfGenerations = numberOfGenerations
        self.typeOfSelection = typeOfSelection
        self.crossoverType = crossoverType
        self.crossoverParameter = crossoverParameter
        self.mutationParameter = mutationParameter
        return

    def solve(self):
        generation = Population()
        generation.InitializeStartPopulation(self.populationSize, self.itemsData)
        bestSolution = generation.ReturnBestFitted()
        fitnessHistory = [bestSolution.fitness]
        for i in range(self.numberOfGenerations):
            generation = Selection.Selection(typeOfSelection=self.typeOfSelection, population=generation)
            generation = Crossover.CreateNewPopulation(generation, self.populationSize, self.crossoverType, self.crossoverParameter, self.mutationParameter)

            #for testing:
            # print(f"Generation {i+1} best solution: ")
            # PrintItems(generation.ReturnBestFitted().items)

            if(generation.ReturnBestFitted().fitness > bestSolution.fitness):
                print(f"Found in {i+1}generations")
                bestSolution = generation.ReturnBestFitted()

            fitnessHistory.append(bestSolution.fitness)

        return bestSolution, fitnessHistory

class Item():

    def __init__(self, value, weight):
        self.value = value
        self.weight = weight
        return


def ReturnListOfItems(itemsRawData = [], numberOfItems = int()):
        listOfItems = []
        for i in range(0, numberOfItems):
            currentItem = itemsRawData[i]

            item = Item(currentItem[0], currentItem[1])

            listOfItems.append(item)
        return listOfItems

def PrintItems(items):
    totalWeight = 0
    totalValue = 0
    for i in range(len(items)):
        print(items[i].value, items[i].weight)
        totalWeight += items[i].weight
        totalValue += items[i].value
    print("Total Value: ", totalValue, "Total Weight: ", totalWeight)

def ImportDataFromFile(filePath):
    itemsRawData = []
    with open(filePath, 'r') as file:
        numberOfItems, maxWeight = map(int, file.readline().strip().split())
        for _ in range(numberOfItems):
            line = file.readline()

            if not line.strip():
                break

            value, weight = map(int, line.strip().split())
            itemsRawData.append([value, weight])
    items = ReturnListOfItems(itemsRawData, numberOfItems=numberOfItems)
    return items, maxWeight, numberOfItems

def ImportOptimum(filePath):
    with open(filePath, 'r') as file:
        line = file.readline()
        if not line.strip():
            raise ValueError("Optimum file is empty.")
        optimum = int(line.strip())
    return optimum

def ReadInteger(prompt, minimum):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")
            continue

        if value < minimum:
            print(f"Please enter a number greater than or equal to {minimum}.")
            continue

        return value


def ReadChoice(prompt, choices):
    while True:
        choice = ReadInteger(prompt, 1)
        if choice in choices:
            return choice
        print(f"Please choose one of: {', '.join(str(value) for value in choices)}.")


def ReadProbability(prompt):
    while True:
        try:
            value = float(input(prompt))
        except ValueError:
            print("Please enter a number between 0 and 1.")
            continue

        if not math.isfinite(value) or not 0 <= value <= 1:
            print("Please enter a number between 0 and 1.")
            continue

        return value


def RunMenu():
    global itemsData, maxWeight, numberOfItems

    while True:
        filePath = input("Choose path to data file (type Q to quit): ").strip()
        if filePath.upper() == "Q":
            return

        try:
            loadedItems, loadedMaxWeight, loadedNumberOfItems = ImportDataFromFile(filePath)
        except (OSError, ValueError, IndexError) as error:
            print(f"Could not read data file: {error}")
            continue

        if not loadedItems:
            print("No items found in the file. Please check the file format and try again.")
            continue

        populationSize = ReadInteger("Choose population size: ", 1)
        numberOfGenerations = ReadInteger("Choose number of generations: ", 0)
        crossoverParameter = ReadProbability("Choose crossover parameter (0-1): ")
        mutationParameter = ReadProbability("Choose mutation parameter (0-1): ")
        selectionChoice = ReadChoice(
            "Choose selection type (1 - ROULETTE, 2 - RANKING, 3 - TOURNAMENT): ",
            (1, 2, 3),
        )
        if selectionChoice == SelectionType.TOURNAMENT.value and populationSize < 3:
            print("Tournament selection requires a population size of at least 3.")
            populationSize = ReadInteger("Choose population size: ", 3)

        crossoverChoice = ReadChoice(
            "Choose crossover type (1 - ONE_POINT, 2 - TWO_POINT): ",
            (1, 2),
        )

        itemsData = loadedItems
        maxWeight = loadedMaxWeight
        numberOfItems = loadedNumberOfItems

        knapsackAlgorithm = KnapsackAlgorithm(
            itemsData,
            populationSize,
            numberOfGenerations,
            SelectionType(selectionChoice),
            CrossoverType(crossoverChoice),
            crossoverParameter,
            mutationParameter,
        )
        winningItems = knapsackAlgorithm.solve().items
        print("Global best solution:")
        PrintItems(winningItems)

def RunPredefinedConfigurations():
    global itemsData, maxWeight, numberOfItems

    filePath = input("Choose path to data file (type Q to quit): ").strip()
    if filePath.upper() == "Q":
        exit()
    try:
        loadedItems, loadedMaxWeight, loadedNumberOfItems = ImportDataFromFile(filePath)
    except (OSError, ValueError, IndexError) as error:
        print(f"Could not read data file: {error}")
        exit()

    if not loadedItems:
        print("No items found in the file. Please check the file format and try again.")
        exit()

    itemsData = loadedItems
    maxWeight = loadedMaxWeight
    numberOfItems = loadedNumberOfItems

    optimumPath = input("Choose path to optimum file (type Q to quit): ").strip()
    if optimumPath.upper() == "Q":
        exit()
    try:
        OPTIMUM = ImportOptimum(optimumPath)
    except (OSError, ValueError) as error:
        print(f"Could not read optimum file: {error}")
        exit()

    results = {}

    configurations = [
        (0.01, 0.6),
        (0.05, 0.8),
        (0.10, 1.0)
    ]

    for mutation, crossover in configurations:

        knapsackAlgorithm = KnapsackAlgorithm(
            itemsData=itemsData,
            populationSize=300,
            numberOfGenerations=600,
            typeOfSelection=SelectionType.ROULETTE,
            crossoverType=CrossoverType.ONE_POINT,
            mutationParameter=mutation,
            crossoverParameter=crossover
        )

        bestSolution, history = knapsackAlgorithm.solve()

        label = f"Mutation={mutation}, Crossover={crossover}"

        results[label] = history

    DrawChart(
        results,
        datasetName=Path(filePath).stem,
        optimum=OPTIMUM
    )

#commented out for documentation. if you want to run the program yourself, uncomment the following lines and comment the first one
if __name__ == "__main__":
    RunPredefinedConfigurations()
#     RunMenu()

#TO DO:
#1. implement tornament selection - check
#2. implement krzyżowanie dwupunktowe cokolwiek to jest - check
#3. customize parameters of the algorithm (wybor selekcji, wybor krzyzowania, wybor wspolczynnika mutacji) - check
#4. zrob menu dla uzytkownika, aby mogl sb te parametry ustawic - check
#5. dorób wykresy zgodnie z zadaniem
#6. napisz sprawozdanie
