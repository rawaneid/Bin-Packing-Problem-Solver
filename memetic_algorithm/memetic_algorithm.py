import math
import random
import time

import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "genetic_algorithm"))
from genetic_algorithm import decode_chromosome, calculate_fitness
from genetic_algorithm import initial_population, elites, tournament, order_crossover, insertion_mutation
from local_search import local_search


def evaluate(chromosome, items, capacity):
    bins = decode_chromosome(chromosome, items, capacity)
    return calculate_fitness(bins, items, capacity), bins


def lower_bound(items, capacity):
    return math.ceil(sum(items) / capacity)


def run_memetic_algorithm(items, capacity, pop_size=50, generations=100, mutation_rate=0.15,
                          tournament_size=3, elite_count=2, use_local_search=True, ls_attempts=20,
                          survivors="generational", patience=None, seed=None):
    """
    MA = GA + local search on every child (use_local_search=False gives the plain GA).

    survivors : "generational" (elites + children)   or
                "mu_plus_lambda" (parents and children compete, the best pop_size survive)
    patience  : stop early after this many generations without improvement (None = never)
    """
    if seed is not None:
        random.seed(seed)
    start = time.perf_counter()

    def make_child(population, fitnesses):
        parent1 = tournament(population, fitnesses, tournament_size)
        parent2 = tournament(population, fitnesses, tournament_size)
        child = insertion_mutation(order_crossover(parent1, parent2), mutation_rate)
        return local_search(child, items, capacity, ls_attempts) if use_local_search else child

    population = initial_population(len(items), pop_size)
    best_fitness, best_bins, history, stall = -1, None, [], 0

    for generation in range(generations + 1):
        # evaluate the population and remember the best solution so far
        fitnesses = [evaluate(c, items, capacity)[0] for c in population]
        top = max(range(pop_size), key=lambda i: fitnesses[i])
        if fitnesses[top] > best_fitness:
            best_fitness, best_bins = evaluate(population[top], items, capacity)
            stall = 0
        else:
            stall += 1
        history.append(best_fitness)

        # termination: all generations done, or no improvement for `patience` generations
        if generation == generations or (patience is not None and stall >= patience):
            break

        # survivors' selection
        if survivors == "generational":
            new_population = elites(population, fitnesses, elite_count)
            while len(new_population) < pop_size:
                new_population.append(make_child(population, fitnesses))
        else:
            children = [make_child(population, fitnesses) for _ in range(pop_size)]
            pool_fitness = fitnesses + [evaluate(c, items, capacity)[0] for c in children]
            new_population = elites(population + children, pool_fitness, pop_size)
        population = new_population

    return {"best_bins": best_bins, "num_bins": len(best_bins), "best_fitness": best_fitness,
            "history": history, "generations": generation, "time": time.perf_counter() - start}
