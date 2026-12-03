from enum import Enum
import math
import random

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
    def CreateNewPopulation(population, population_size: int):
        parents = population.candidates
        new_population = Population()

        if population_size > 0 and not parents:
            raise ValueError("Nie można tworzyć potomstwa z pustej populacji")

        while len(new_population.candidates) < population_size:
            parent1, parent2 = random.choices(parents, k=2)
            child = Crossover.CrossoverOnePoint(parent1, parent2)
            child = Crossover.Mutate(child)
            child.CalculateFitness()
            new_population.AddToPopulation(child)

        return new_population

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
    def Mutate(child, mutationParameter = 0.3):
        #decide if to mutate depending on mutation parameter
        if (random.random() < mutationParameter):
            #nie mutuj
            return child

        available_items = [
        item for item in itemsData
        if item not in child.items
        ]

        #decide how to mutate (remove/add item)
        if (random.random() < 0.5 and len(child.items) > 1): #remove
            random_item = random.choice(child.items)
            child.items.remove(random_item)
        else: #add
            random_item = random.choice(available_items)
            child.items.append(random_item)

        return child


class KnapsackAlgorithm():

    def __init__(self, itemsData, populationSize: int, numberOfGenerations: int, typeOfSelection:SelectionType):
        self.itemsData = itemsData
        self.populationSize = populationSize
        self.numberOfGenerations = numberOfGenerations
        self.typeOfSelection = typeOfSelection
        return

    def solve(self):
        generation = Population()
        generation.InitializeStartPopulation(self.populationSize, self.itemsData)
        bestSolution = generation.ReturnBestFitted()
        for i in range(self.numberOfGenerations):
            generation = Selection.Selection(typeOfSelection=self.typeOfSelection, population=generation)
            generation = Crossover.CreateNewPopulation(generation, self.populationSize)

            #for testing:
            # print(f"Generation {i+1} best solution: ")
            # PrintItems(generation.ReturnBestFitted().items)

            if(generation.ReturnBestFitted().fitness > bestSolution.fitness):
                print(f"Found in {i+1}generations")
                bestSolution = generation.ReturnBestFitted()

        return bestSolution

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

    
itemsData, maxWeight, numberOfItems = ImportDataFromFile(r"C:\Users\karos\OneDrive\Dokumenty\GitHub\Knapsack-Problem-AG-\dane AG\dane AG\low-dimensional\f1_l-d_kp_10_269")

knapsackAlgorithm = KnapsackAlgorithm(itemsData,30,10, SelectionType.TOURNAMENT)
winningItems = knapsackAlgorithm.solve().items
print("global best solution:")
PrintItems(winningItems)

#TO DO:
#1. implement tornament selection - check
#2. implement krzyżowanie dwupunktowe cokolwiek to jest
#3. customize parameters of the algorithm (wybor selekcji, wybor krzyzowania, wybor wspolczynnika mutacji)
#4. zrob menu dla uzytkownika, aby mogl sb te parametry ustawic
#5. dorób wykresy zgodnie z zadaniem
#6. napisz sprawozdanie
