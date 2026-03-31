# src/distance.py
import itertools
import math
from functools import reduce
import operator

def calculate_distance(S, target):
    """
    Calculates the minimum XOR distance from base S to the target.
    Distance d means the target can be formed by XORing d+1 elements of S.
    We check up to distance 3 (XORing 4 elements).
    """
    if target in S:
        return 0
        
    # d=1 (2 elements), d=2 (3 elements), d=3 (4 elements)
    for d in [1, 2, 3]:
        for combo in itertools.combinations(S, d + 1):
            if reduce(operator.xor, combo) == target:
                return d
                
    return float('inf')

def update_Dist(S, Y):
    return {y: calculate_distance(S, y) for y in Y if y not in S}

def get_sum_and_norm(dist_dict):
    valid_dists = [d for d in dist_dict.values() if d != float('inf')]
    if not valid_dists:
        return float('inf'), -1.0
        
    sum_val = sum(valid_dists)
    norm_val = math.sqrt(sum(d * d for d in valid_dists))
    return sum_val, norm_val