import math
import random
import time

# decoder: turns a chromosome (a permutation of item indices) into bins
def decode_chromosome(chromosome, items, capacity):
   
    if capacity <= 0:
        raise ValueError("Bin capacity must be positive.")

    if any(size <= 0 or size > capacity for size in items):
        raise ValueError("Invalid item size.")

    if sorted(chromosome) != list(range(len(items))):
        raise ValueError("Invalid chromosome permutation.")

    # Best Fit packing
    bins = []
    remaining_capacity = []

    for item_index in chromosome:

        item_size = items[item_index]

        best_bin = -1
        minimum_remaining = float("inf")

        for i in range(len(bins)):

            if remaining_capacity[i] >= item_size:

                space_after_placement = (
                    remaining_capacity[i] - item_size
                )

                if space_after_placement < minimum_remaining:
                    minimum_remaining = space_after_placement
                    best_bin = i

        if best_bin != -1:

            bins[best_bin].append(item_index)
            remaining_capacity[best_bin] -= item_size

        else:

            bins.append([item_index])
            remaining_capacity.append(capacity - item_size)

    return bins

# fitness function: scores a packing (higher = better)
def calculate_fitness(bins, items, capacity):
    
    if capacity <= 0:
        raise ValueError("Bin capacity must be positive.")

    if not bins:
        return 0.0

    total_fitness = 0.0

    for bin_items in bins:

        bin_load = sum(items[index] for index in bin_items)

        if bin_load > capacity:
            raise ValueError("Bin capacity exceeded.")

        total_fitness += (bin_load / capacity) ** 2

    return total_fitness / len(bins)

# initial_population: random permutations of the item indices
def initial_population(n_items, pop_size):
    population = []
    for _ in range(pop_size):
        chromosome = list(range(n_items))
        random.shuffle(chromosome)
        population.append(chromosome)
    return population

# tournament selection
def tournament(population, fitnesses, k=3):
    winner = max(random.sample(range(len(population)), k), key=lambda i: fitnesses[i])
    return population[winner][:]


# order crossover
def order_crossover(parent1, parent2):
    a, b = sorted(random.sample(range(len(parent1)), 2))
    middle = parent1[a:b + 1]
    rest = [gene for gene in parent2 if gene not in middle]
    return rest[:a] + middle + rest[a:]


# insertion mutation
def insertion_mutation(chromosome, rate):
    chromosome = chromosome[:]
    if random.random() < rate:
        i, j = random.sample(range(len(chromosome)), 2)
        chromosome.insert(j, chromosome.pop(i))
    return chromosome

# elitism helper: returns copies of the "count" best individuals
def elites(population, fitnesses, count):
    order = sorted(range(len(population)), key=lambda i: fitnesses[i], reverse=True)
    return [population[i][:] for i in order[:count]]


# evaluation: decode a chromosome then score it
def evaluate(chromosome, items, capacity):
    bins = decode_chromosome(chromosome, items, capacity)
    return calculate_fitness(bins, items, capacity), bins

# lower bound: theoretical minimum number of bins
def lower_bound(items, capacity):
    return math.ceil(sum(items) / capacity)

# main genetic algorithm function
def run_genetic_algorithm(items, capacity, pop_size=50, generations=200, mutation_rate=0.15,
                          tournament_size=3, elite_count=25,
                          patience=50, seed=None):
    
    # makes the randomness repeatable, so we can test and compare runs fairly
    if seed is not None:
        random.seed(seed)
    start = time.perf_counter()

    # makes one child
    def make_child(population, fitnesses):

        parent1 = tournament(
            population,
            fitnesses,
            tournament_size
        )

        parent2 = tournament(
            population,
            fitnesses,
            tournament_size
        )

        child = order_crossover(parent1, parent2)

        child = insertion_mutation(child, mutation_rate)

        return child

    # start with 50 random packing orders
    population = initial_population(len(items), pop_size)
    reached_at = None
    best_fitness, best_bins, history = -1, None, []

    for generation in range(generations + 1):
        # score everyone in the current population
        fitnesses = [evaluate(c, items, capacity)[0] for c in population]

        # if this is the best so far, update the record
        top = max(range(pop_size), key=lambda i: fitnesses[i])
        if fitnesses[top] > best_fitness:
            best_fitness, best_bins = evaluate(population[top], items, capacity)
        history.append(best_fitness)

        # note the first generation that hits the minimum possible number of bins
        if reached_at is None and len(best_bins) == lower_bound(items, capacity):
            reached_at = generation

        # every 50 generations, check if the best fitness improved since the last check
        stuck = (patience is not None and generation > 0 and generation % patience == 0
                 and history[generation] <= history[generation - patience])

        # stop if no improvement or max generations reached
        limit = generation == generations
        if stuck or limit:
            reason = "no improvement" if stuck else "maximum generations"
            break

        # make 50 children from the current population
        children = [make_child(population, fitnesses) for _ in range(pop_size)]
        child_fitnesses = [evaluate(c, items, capacity)[0] for c in children]
        keep = elite_count
        

        # next generation = best 25 parents + best 25 children
        new_population = (elites(population, fitnesses, keep)
                          + elites(children, child_fitnesses, pop_size - keep))
        population = new_population

    # send back everything about the run
    return {"reached_at": reached_at, "best_bins": best_bins, "num_bins": len(best_bins), "best_fitness": best_fitness,
            "history": history, "generations": generation, "stopped_by": reason, "time": time.perf_counter() - start}

if __name__ == "__main__":
    rng = random.Random(1)
    items = [rng.randint(20, 100) for _ in range(100)]
    capacity = 150
    r = run_genetic_algorithm(items, capacity, seed=1)
    print("Lower bound :", lower_bound(items, capacity))
    print("GA bins used:", r["num_bins"], "| fitness:", round(r["best_fitness"], 4),
          "| generations:", r["generations"], "| time:", round(r["time"], 3), "s")
    print("Reached lower bound at generation:", r["reached_at"])
    print("Stopped by  :", r["stopped_by"])
    for i, b in enumerate(r["best_bins"], 1):
        print(f"  Bin {i}: {[items[j] for j in b]} (load {sum(items[j] for j in b)}/{capacity})")
    import matplotlib.pyplot as plt; plt.step(range(len(r["history"])), r["history"], where="post"); plt.xlabel("generation"); plt.ylabel("best fitness"); plt.title("Convergence graph"); plt.show()
