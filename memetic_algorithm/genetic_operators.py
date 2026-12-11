import random


def initial_population(n_items, pop_size):
    """Random orderings of the item indices 0 .. n_items-1."""
    population = []
    for _ in range(pop_size):
        chromosome = list(range(n_items))
        random.shuffle(chromosome)
        population.append(chromosome)
    return population


# ---------------- parent selection ----------------
def tournament(population, fitnesses, k=3):
    """Pick k random individuals and return a copy of the fittest one."""
    winner = max(random.sample(range(len(population)), k), key=lambda i: fitnesses[i])
    return population[winner][:]


def roulette(population, fitnesses, k=None):
    """Fitness-proportional selection (k is ignored, kept so both have the same signature)."""
    return random.choices(population, weights=fitnesses)[0][:]


# ---------------- crossover ----------------
def order_crossover(parent1, parent2):
    """OX: keep a slice of parent1, fill the rest in the order the items appear in parent2."""
    a, b = sorted(random.sample(range(len(parent1)), 2))
    middle = parent1[a:b + 1]
    rest = [gene for gene in parent2 if gene not in middle]
    return rest[:a] + middle + rest[a:]


def pmx_crossover(parent1, parent2):
    """PMX: keep a slice of parent1, place the other genes of parent2 using the slice mapping."""
    n = len(parent1)
    a, b = sorted(random.sample(range(n), 2))
    child = [None] * n
    child[a:b + 1] = parent1[a:b + 1]
    for i in range(a, b + 1):
        gene = parent2[i]
        if gene in child[a:b + 1]:
            continue
        pos = i
        while a <= pos <= b:
            pos = parent2.index(parent1[pos])
        child[pos] = gene
    return [child[i] if child[i] is not None else parent2[i] for i in range(n)]


# ---------------- mutation ----------------
def swap_mutation(chromosome, rate):
    """With probability `rate`, swap two random positions."""
    chromosome = chromosome[:]
    if random.random() < rate:
        i, j = random.sample(range(len(chromosome)), 2)
        chromosome[i], chromosome[j] = chromosome[j], chromosome[i]
    return chromosome


def insertion_mutation(chromosome, rate):
    """With probability `rate`, take one item out and insert it at another position."""
    chromosome = chromosome[:]
    if random.random() < rate:
        i, j = random.sample(range(len(chromosome)), 2)
        chromosome.insert(j, chromosome.pop(i))
    return chromosome


# ---------------- elitism ----------------
def elites(population, fitnesses, count):
    """Copies of the `count` fittest individuals."""
    order = sorted(range(len(population)), key=lambda i: fitnesses[i], reverse=True)
    return [population[i][:] for i in order[:count]]


SELECTION = {"tournament": tournament, "roulette": roulette}
CROSSOVER = {"ox": order_crossover, "pmx": pmx_crossover}
MUTATION = {"swap": swap_mutation, "insertion": insertion_mutation}
