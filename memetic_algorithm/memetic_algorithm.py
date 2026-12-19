
import math
import random
import time
import os
import sys

# Import Genetic Algorithm modules and functions.
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "genetic_algorithm"))

from genetic_algorithm import decode_chromosome, calculate_fitness
from genetic_algorithm import initial_population, elites, tournament, order_crossover, insertion_mutation, make_child
from local_search import local_search


# Evaluate the chromosome by calculating its fitness.
def evaluate(chromosome, items, capacity):
    bins = decode_chromosome(chromosome, items, capacity)
    return calculate_fitness(bins, items, capacity), bins


# The main Memetic Algorithm function.
# Defaults are small so demo runs finish quickly and we see the memetic work sooner (local search is slow).
# To compare with the GA, we set the same settings in the GUI.
def run_memetic_algorithm(items, capacity, pop_size=50, generations=100, mutation_rate=0.15,
                          tournament_size=3, elite_count=2, use_local_search=True, ls_attempts=20,
                          patience=None, seed=None):

    # Set random seed and start execution timer.
    if seed is not None:
        random.seed(seed)

    start = time.perf_counter()


    # INITIALIZE THE POPULATION
    population = initial_population(len(items), pop_size)
    best_fitness, best_bins, history = -1, None, []


    # MAIN GENERATION LOOP
    for generation in range(generations + 1):

        # Evaluate the population.
        fitnesses = [evaluate(c, items, capacity)[0] for c in population]

        # Find the best chromosome.
        top = max(range(pop_size), key=lambda i: fitnesses[i])


        # UPDATE THE BEST SOLUTION
        if fitnesses[top] > best_fitness:
            best_fitness, best_bins = evaluate(population[top], items, capacity)

        # Store the best fitness.
        history.append(best_fitness)


        # TERMINATION CONDITION: every `patience` generations, check if the best fitness improved since the last check
        stuck = (patience is not None and generation > 0 and generation % patience == 0
                 and history[generation] <= history[generation - patience])
        if stuck or generation == generations:
            break


        # make pop_size children, each improved by local search
        children = []
        for _ in range(pop_size):
            child = make_child(population, fitnesses, tournament_size, mutation_rate)
            if use_local_search:
                child = local_search(child, items, capacity, ls_attempts)
            children.append(child)
        child_fitnesses = [evaluate(c, items, capacity)[0] for c in children]

        # UPDATE THE POPULATION
        population = (elites(population, fitnesses, elite_count)
                      + elites(children, child_fitnesses, pop_size - elite_count))
        

    # RETURN FINAL RESULTS
    return {
        "best_bins": best_bins,
        "num_bins": len(best_bins),
        "best_fitness": best_fitness,
        "history": history,
        "generations": generation,
        "time": time.perf_counter() - start
    }
