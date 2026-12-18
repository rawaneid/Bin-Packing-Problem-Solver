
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
def run_memetic_algorithm(items, capacity, pop_size=50, generations=100, mutation_rate=0.15,
                          tournament_size=3, elite_count=2, use_local_search=True, ls_attempts=20,
                          patience=None, seed=None):

    # Set random seed and start execution timer.
    if seed is not None:
        random.seed(seed)

    start = time.perf_counter()


    # INITIALIZE THE POPULATION
    population = initial_population(len(items), pop_size)
    best_fitness, best_bins, history, stall = -1, None, [], 0


    # MAIN GENERATION LOOP
    for generation in range(generations + 1):

        # Evaluate the population.
        fitnesses = [evaluate(c, items, capacity)[0] for c in population]

        # Find the best chromosome.
        top = max(range(pop_size), key=lambda i: fitnesses[i])


        # UPDATE THE BEST SOLUTION
        if fitnesses[top] > best_fitness:
            best_fitness, best_bins = evaluate(population[top], items, capacity)
            stall = 0
        else:
            stall += 1

        # Store the best fitness.
        history.append(best_fitness)


        # TERMINATION CONDITION
        if generation == generations or (patience is not None and stall >= patience):
            break


        # GENERATIONAL SURVIVOR SELECTION
        new_population = elites(population, fitnesses, elite_count)

        while len(new_population) < pop_size:

            # Generate a child using GA operators.
            child = make_child(population, fitnesses, tournament_size, mutation_rate)

            # Apply Local Search if enabled.
            if use_local_search:
                child = local_search(child, items, capacity, ls_attempts)

            # Add the child to the new population.
            new_population.append(child)


        # UPDATE THE POPULATION
        population = new_population


    # RETURN FINAL RESULTS
    return {
        "best_bins": best_bins,
        "num_bins": len(best_bins),
        "best_fitness": best_fitness,
        "history": history,
        "generations": generation,
        "time": time.perf_counter() - start
    }
