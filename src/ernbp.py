# src/ernbp.py
import itertools
import random
from src.distance import update_Dist, get_sum_and_norm

class ERNBP_Optimizer:
    def __init__(self, inputs, targets, nonlinear_gates):
        self.S = set(inputs)
        self.Y = set(targets)
        self.nonlinear_gates = nonlinear_gates
        self.circuit_log = []
        
    def optimize(self):
        iteration = 1
        
        while not self.Y.issubset(self.S):
            # 1. New Pre-emptive Strategy (Nonlinear Gates)
            nonlinear_triggered = False
            for gate in self.nonlinear_gates:
                g_out = gate['output']
                r1, r2 = gate['inputs']
                
                if g_out not in self.S and r1 in self.S and r2 in self.S:
                    self.S.add(g_out)
                    self.circuit_log.append(f"NL_GATE: {g_out} = {gate['type']}({r1}, {r2})")
                    nonlinear_triggered = True
                    break
            if nonlinear_triggered: continue
                
            # 2. Standard Pre-emptive Strategy (Distance = 1)
            dist_dict = update_Dist(self.S, self.Y)
            dist_1_targets = [y for y, d in dist_dict.items() if d == 1]
            if dist_1_targets:
                target = dist_1_targets[0]
                for v in self.S:
                    if (target ^ v) in self.S:
                        self.S.add(target)
                        self.circuit_log.append(f"XOR_GATE: {target} = {v} ^ {target ^ v} (Pre-emptive)")
                        break
                continue
                
            # 3. Competition (Greedy Choice with Random Tie-Breaking)
            best_pairs = []
            best_sum = float('inf')
            best_norm = -1.0
            
            for v1, v2 in itertools.combinations(self.S, 2):
                w = v1 ^ v2
                if w in self.S: continue
                    
                S_temp = self.S.copy()
                S_temp.add(w)
                
                temp_dist = update_Dist(S_temp, self.Y)
                current_sum, current_norm = get_sum_and_norm(temp_dist)
                
                if current_sum < best_sum:
                    best_sum = current_sum
                    best_norm = current_norm
                    best_pairs = [(v1, v2, w)] # Reset list with new best
                elif current_sum == best_sum and current_sum != float('inf'):
                    if current_norm > best_norm:
                        best_norm = current_norm
                        best_pairs = [(v1, v2, w)] # Reset list with new best
                    elif current_norm == best_norm:
                        best_pairs.append((v1, v2, w)) # Add tie to list
                        
            # If everything is inf, pick a random pair to escape the blind spot
            if not best_pairs:
                v1, v2 = random.sample(list(self.S), 2)
                w = v1 ^ v2
                while w in self.S:
                    v1, v2 = random.sample(list(self.S), 2)
                    w = v1 ^ v2
                best_pairs = [(v1, v2, w)]

            # The 'R' in RNBP: Randomly pick from the best tied pairs
            v1, v2, w = random.choice(best_pairs)
            self.S.add(w)
            self.circuit_log.append(f"XOR_GATE: {w} = {v1} ^ {v2} (Competition)")
            iteration += 1
            
        return self.circuit_log