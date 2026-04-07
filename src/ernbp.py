# src/ernbp.py
import itertools
import random
from src.distance import update_Dist, get_sum_and_norm

class ERNBPEngine:
    def __init__(self, inputs, targets, nonlinear_gates):
        self.S = set(inputs)
        self.Y = set(targets)
        self.nl_gates = nonlinear_gates
        self.circuit_log = []  # Records every gate we build
        
    def optimize(self):
        # Keep looping until all targets (Y) are inside our base (S)
        while not self.Y.issubset(self.S):
            
            # --- PHASE 1: The "Red Text" Strategy (Nonlinear Gates) ---
            nl_triggered = False
            for gate in self.nl_gates:
                out = gate["out"]
                in1 = gate["in1"]
                in2 = gate["in2"]
                
                # If we haven't built this gate yet, BUT we have its inputs ready
                if out not in self.S and in1 in self.S and in2 in self.S:
                    self.S.add(out)
                    self.circuit_log.append(("NL", out, in1, in2, gate["type"]))
                    nl_triggered = True
                    break # Stop and restart loop
            
            if nl_triggered:
                continue
                
            # --- PHASE 2: Standard Pre-emptive Strategy (Distance = 1) ---
            dists = update_Dist(self.S, self.Y)
            dist_1_targets = [y for y, d in dists.items() if d == 1]
            
            if dist_1_targets:
                target = dist_1_targets[0]
                # Find which two nodes in S can build this target
                for v in self.S:
                    if (target ^ v) in self.S:
                        self.S.add(target)
                        self.circuit_log.append(("XOR", target, v, target ^ v))
                        break
                continue
                
            # --- PHASE 3: The Competition (Sum and Norm) ---
            best_pairs = []
            best_sum = float('inf')
            best_norm = -1.0
            
            # Generate every possible new XOR combination from our Base S
            for v1, v2 in itertools.combinations(self.S, 2):
                w = v1 ^ v2
                if w in self.S:
                    continue # Skip if we already built this
                    
                # Test adding 'w' to a temporary Base
                temp_S = self.S.copy()
                temp_S.add(w)
                
                # Check how much this new node helps our targets
                temp_dists = update_Dist(temp_S, self.Y)
                c_sum, c_norm = get_sum_and_norm(temp_dists)
                
                # Strategy 1 & 2: Keep the pairs with the lowest Sum and highest Norm
                if c_sum < best_sum:
                    best_sum = c_sum
                    best_norm = c_norm
                    best_pairs = [(v1, v2, w)] # New absolute best
                elif c_sum == best_sum and c_sum != float('inf'):
                    if c_norm > best_norm:
                        best_norm = c_norm
                        best_pairs = [(v1, v2, w)] # New norm best
                    elif c_norm == best_norm:
                        best_pairs.append((v1, v2, w)) # It's a tie, add to list
                        
            # Blind spot check: If everything returned infinity, make a random guess
            if not best_pairs:
                v1, v2 = random.sample(list(self.S), 2)
                best_pairs = [(v1, v2, v1 ^ v2)]

            # The 'R' in RNBP: Randomly pick the winner from all tied best pairs
            win_v1, win_v2, win_w = random.choice(best_pairs)
            self.S.add(win_w)
            self.circuit_log.append(("XOR", win_w, win_v1, win_v2))
            
        return self.circuit_log