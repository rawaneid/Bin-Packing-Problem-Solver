import math
import random
import time

def decode_chromosome(chromosome, items, capacity):
   
    if capacity <= 0:
        raise ValueError("Bin capacity must be positive.")

    if any(size <= 0 or size > capacity for size in items):
        raise ValueError("Invalid item size.")

    if sorted(chromosome) != list(range(len(items))):
        raise ValueError("Invalid chromosome permutation.")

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


def initial_population(n_items, pop_size):
    population = []
    for _ in range(pop_size):
        chromosome = list(range(n_items))
        random.shuffle(chromosome)
        population.append(chromosome)
    return population


def tournament(population, fitnesses, k=3):
    winner = max(random.sample(range(len(population)), k), key=lambda i: fitnesses[i])
    return population[winner][:]



def order_crossover(parent1, parent2):
    a, b = sorted(random.sample(range(len(parent1)), 2))
    middle = parent1[a:b + 1]
    rest = [gene for gene in parent2 if gene not in middle]
    return rest[:a] + middle + rest[a:]



def insertion_mutation(chromosome, rate):
    chromosome = chromosome[:]
    if random.random() < rate:
        i, j = random.sample(range(len(chromosome)), 2)
        chromosome.insert(j, chromosome.pop(i))
    return chromosome


def elites(population, fitnesses, count):
    order = sorted(range(len(population)), key=lambda i: fitnesses[i], reverse=True)
    return [population[i][:] for i in order[:count]]



def evaluate(chromosome, items, capacity):
    bins = decode_chromosome(chromosome, items, capacity)
    return calculate_fitness(bins, items, capacity), bins


def lower_bound(items, capacity):
    return math.ceil(sum(items) / capacity)


def run_genetic_algorithm(items, capacity, pop_size=50, generations=200, mutation_rate=0.15,
                          tournament_size=3, elite_count=25,
                          survivors="replace_worst", patience=50, seed=None):
    
    if seed is not None:
        random.seed(seed)
    start = time.perf_counter()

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

    population = initial_population(len(items), pop_size)
    reached_at = None
    best_fitness, best_bins, history, stall = -1, None, [], 0

    for generation in range(generations + 1):
        fitnesses = [evaluate(c, items, capacity)[0] for c in population]
        top = max(range(pop_size), key=lambda i: fitnesses[i])
        if fitnesses[top] > best_fitness:
            best_fitness, best_bins = evaluate(population[top], items, capacity)
            stall = 0
        else:
            stall += 1
        history.append(best_fitness)
        if reached_at is None and len(best_bins) == lower_bound(items, capacity):
            reached_at = generation

        stuck = (patience is not None and generation > 0 and generation % patience == 0
                 and history[generation] <= history[generation - patience])

        limit = generation == generations
        if stuck or limit:
            reason = "no improvement" if stuck else "maximum generations"
            break

        if survivors == "replace_worst":
            children = [make_child(population, fitnesses) for _ in range(pop_size)]
            child_fitnesses = [evaluate(c, items, capacity)[0] for c in children]
            keep = elite_count
            

            new_population = (elites(population, fitnesses, keep)
                              + elites(children, child_fitnesses, pop_size - keep))
        elif survivors == "generational":
            new_population = elites(population, fitnesses, elite_count)
            while len(new_population) < pop_size:
                new_population.append(make_child(population, fitnesses))
        else:
            children = [make_child(population, fitnesses) for _ in range(pop_size)]
            pool_fitness = fitnesses + [evaluate(c, items, capacity)[0] for c in children]
            new_population = elites(population + children, pool_fitness, pop_size)
        population = new_population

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
