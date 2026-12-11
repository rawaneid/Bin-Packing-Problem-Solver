
def calculate_fitness(bins, items, capacity):
    """
    Calculate Falkenauer fitness with k = 2.

    Higher fitness means a better solution.
    """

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
