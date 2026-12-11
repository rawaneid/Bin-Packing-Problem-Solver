
def decode_chromosome(chromosome, items, capacity):
    """
    Decode a chromosome into bins using Best Fit.

    chromosome: permutation of item indices
    items: list of item sizes
    capacity: maximum capacity of each bin

    Returns:
        A list of bins, where each bin contains item indices.
    """

    # Validate capacity
    if capacity <= 0:
        raise ValueError("Bin capacity must be positive.")

    # Validate item sizes
    if any(size <= 0 or size > capacity for size in items):
        raise ValueError("Invalid item size.")

    # Validate chromosome
    if sorted(chromosome) != list(range(len(items))):
        raise ValueError("Invalid chromosome permutation.")

    bins = []
    remaining_capacity = []

    # Process items in chromosome order
    for item_index in chromosome:

        item_size = items[item_index]

        best_bin = -1
        minimum_remaining = float("inf")

        # Find the best bin for the current item
        for i in range(len(bins)):

            if remaining_capacity[i] >= item_size:

                space_after_placement = (
                    remaining_capacity[i] - item_size
                )

                if space_after_placement < minimum_remaining:
                    minimum_remaining = space_after_placement
                    best_bin = i

        # Place item in the best bin
        if best_bin != -1:

            bins[best_bin].append(item_index)
            remaining_capacity[best_bin] -= item_size

        # Open a new bin if no existing bin fits
        else:

            bins.append([item_index])
            remaining_capacity.append(capacity - item_size)

    return bins
