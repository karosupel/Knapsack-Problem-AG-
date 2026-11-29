import math
import random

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
        
        if(totalWeight > 269): #podmienic na wartosc plecaka !!!
            self.fitness = 0
        else:
            self.fitness = totalValue #tutaj zaimplementowac logike przypisywania wartosci na zasadzie value
        

class Selection():
    def __init__(self):
        pass

    def Selection(typeOfSelection):
        match typeOfSelection:
            #roulette
            case 1: print("roulette")
            case 2: print("inna")
            case 3: print("jeszcze inna")
            case _: print("defaultowa")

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
            child = Crossover.MakeChildren(parent1, parent2)
            child.CalculateFitness()
            new_population.AddToPopulation(child)

        return new_population

    @staticmethod
    def MakeChildren(parent1, parent2):
        child = Candidate()

        items = parent1.items + [
            item for item in parent2.items
            if item not in parent1.items
        ] #wszystkie możliwe itemy dla tego dziecka

        for item in items:
            present_in_parent1 = item in parent1.items
            present_in_parent2 = item in parent2.items

            if random.choice((present_in_parent1, present_in_parent2)):
                child.items.append(item)

        return child


class KnapsackAlgorithm():

    def __init__(self, itemsData, populationSize: int, numberOfGenerations: int):
        self.itemsData = itemsData
        self.populationSize = populationSize
        self.numberOfGenerations = numberOfGenerations
        return

    def solve(self):
        generation = Population()
        generation.InitializeStartPopulation(self.populationSize, self.itemsData)
        bestSolution = generation.ReturnBestFitted()
        for i in range(self.numberOfGenerations):
            #selekcja
            #krzyżówka
            #zwroc najlepszego kandydata z populacji
            print(f"Generation {i} best solution: ")
            PrintItems(generation.ReturnBestFitted().items)
            if(generation.ReturnBestFitted().fitness > bestSolution.fitness):
                bestSolution = generation.ReturnBestFitted()

        print("Found in " + str(self.numberOfGenerations) + "generations")
        return bestSolution

class Item():

    def __init__(self, weight, value):
        self.weight = weight
        self.value = value
        return


def ReturnListOfItems(itemsRawData = [], numberOfItems = int()):
        listOfItems = []
        for i in range(0, numberOfItems):
            currentItem = itemsRawData[i]

            item = Item(currentItem[0], currentItem[1])

            listOfItems.append(item)
        return listOfItems

def PrintItems(items):
    for i in range(len(items)):
        print(items[i].weight, items[i].value)

itemsRawData = [[55,95],[10,4],[47,60],[5,32],[4,23],[50,72],[8,80],[61,62],[85,65],[87,46]] #to pozniej bedzie importowane z pliku, na razie dane testowe
itemsData = ReturnListOfItems(itemsRawData, 10) #przeksztalcone dane z powyżej na liste typu Item

knapsackAlgorithm = KnapsackAlgorithm(itemsData,10,1)
winningItems = knapsackAlgorithm.solve().items

# print("global best solution:")
# PrintItems(winningItems)
#test twojej matki
#halo git