
import random

import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "genetic_algorithm"))
from genetic_algorithm import decode_chromosome, calculate_fitness


def local_search(chromosome, items, capacity, max_attempts=50):
    """
    Improve a chromosome using Swap-based Local Search.

    A swap is accepted only if it improves Falkenauer fitness.
    Higher fitness is better.
    """

    current = chromosome.copy()

    # Decode and evaluate the initial solution
    current_bins = decode_chromosome(current, items, capacity)

    current_fitness = calculate_fitness(
        current_bins, items, capacity
    )

    size = len(current)

    if size < 2:
        return current

    # Try a fixed number of random swaps
    for _ in range(max_attempts):

        # Select two different positions
        i, j = random.sample(range(size), 2)

        # Create a neighboring solution
        candidate = current.copy()

        candidate[i], candidate[j] = candidate[j], candidate[i]

        # Decode the candidate
        candidate_bins = decode_chromosome(
            candidate, items, capacity
        )

        # Calculate candidate fitness
        candidate_fitness = calculate_fitness(
            candidate_bins, items, capacity
        )

        # Accept only if fitness improves
        if candidate_fitness > current_fitness:

            current = candidate
            current_fitness = candidate_fitness

    return current