# src/distance.py
import itertools
import math
from functools import reduce
import operator

def calculate_distance(S, target):
    """
    Calculates the minimum XOR operations needed to build 'target' from 'S'.
    Checks up to distance 3. Returns float('inf') if it takes more.
    """
    # Distance 0: We already built it!
    if target in S:
        return 0
        
    # Distance 1, 2, or 3
    # d=1 (XOR 2 nodes), d=2 (XOR 3 nodes), d=3 (XOR 4 nodes)
    for d in [1, 2, 3]:
        # Generate all possible combinations of 'd+1' nodes from S
        for combo in itertools.combinations(S, d + 1):
            # XOR all the nodes in this combination together
            if reduce(operator.xor, combo) == target:
                return d
                
    # If we couldn't find a way using 3 or fewer XORs
    return float('inf')

def update_Dist(S, Y):
    """
    Scans all targets in Y. If they aren't built yet, calculates their distance.
    Returns a dictionary: {target_node: distance}
    """
    return {y: calculate_distance(S, y) for y in Y if y not in S}

def get_sum_and_norm(dist_dict):
    """
    Calculates the tie-breakers: Strategy 1 (Sum) and Strategy 2 (Euclidean Norm).
    Important: As per the paper, we ignore targets at Infinity.
    """
    # Filter out the infinity values
    valid_dists = [d for d in dist_dict.values() if d != float('inf')]
    
    # If the radar is completely blind, return the worst possible scores
    if not valid_dists:
        return float('inf'), -1.0
        
    # Strategy 1: Sum of all valid distances
    sum_val = sum(valid_dists)
    
    # Strategy 2: Square root of the sum of squared distances
    norm_val = math.sqrt(sum(d * d for d in valid_dists))
    
    return sum_val, norm_val