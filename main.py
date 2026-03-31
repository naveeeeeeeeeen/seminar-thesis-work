# main.py
from src.gift_sbox import get_gift_config
from src.ernbp import ERNBP_Optimizer

def main():
    print("--- Starting eRNBP Monte Carlo Framework ---")
    
    RUNS = 30
    best_circuit = None
    min_xor_count = float('inf')
    best_nl_count = 0
    
    print(f"Running eRNBP {RUNS} times to find the optimal circuit...")
    
    for i in range(RUNS):
        inputs, targets, nonlinear_gates = get_gift_config()
        optimizer = ERNBP_Optimizer(inputs, targets, nonlinear_gates)
        circuit = optimizer.optimize()
        
        if circuit:
            xor_count = sum(1 for step in circuit if "XOR_GATE" in step)
            nl_count = sum(1 for step in circuit if "NL_GATE" in step)
            
            if xor_count < min_xor_count:
                min_xor_count = xor_count
                best_circuit = circuit
                best_nl_count = nl_count
                print(f"Run {i+1}: New best found! {min_xor_count} XORs.")

    print("\n--- Best Optimized Circuit Synthesized ---")
    for step in best_circuit:
        print(step)
            
    print("\n--- Final Metrics ---")
    print(f"Total XOR Gates Used: {min_xor_count}")
    print(f"Total Nonlinear Gates Used: {best_nl_count}")

if __name__ == "__main__":
    main()