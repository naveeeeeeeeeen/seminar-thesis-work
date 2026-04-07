# main.py
from src.gift_sbox import get_gift_data, name_map
from src.ernbp import ERNBPEngine

def pretty_print_circuit(circuit):
    """
    Translates bitmasks (e.g., 68, 4, 64) back into readable algebra.
    Dynamically names new intermediate nodes as temp_1, temp_2, etc.
    """
    # Make a local copy of our name map (x0, x1, g0, etc.)
    local_names = name_map.copy()
    temp_counter = 1
    
    print("\n--- Optimized Circuit Synthesized ---")
    
    for step in circuit:
        op_type = step[0]
        
        if op_type == "NL":
            _, out, in1, in2, gate_type = step
            n_out = local_names.get(out, f"g_out")
            n_in1 = local_names[in1]
            n_in2 = local_names[in2]
            print(f"NL_GATE:  {n_out:<7} = {gate_type}({n_in1}, {n_in2})")
            
        elif op_type == "XOR":
            _, out, in1, in2 = step
            
            # If we've never seen this output before, it's an intermediate node the algorithm invented!
            if out not in local_names:
                local_names[out] = f"temp_{temp_counter}"
                temp_counter += 1
                
            n_out = local_names[out]
            n_in1 = local_names[in1]
            n_in2 = local_names[in2]
            print(f"XOR_GATE: {n_out:<7} = {n_in1} ^ {n_in2}")

def verify_circuit(circuit):
    """
    Tests the synthesized circuit against all 16 possible 4-bit inputs
    to ensure functional equivalence with the original GIFT-4 S-box.
    """
    print("\n--- Functional Verification ---")
    passed = True
    
    # Test all numbers from 0 to 15 (0000 to 1111 in binary)
    for i in range(16):
        # 1. Extract input bits
        b_x0 = (i >> 0) & 1
        b_x1 = (i >> 1) & 1
        b_x2 = (i >> 2) & 1
        b_x3 = (i >> 3) & 1
        
        # 2. Calculate the expected outputs using the original equations from Table 1
        g0_exp = b_x0 & b_x2
        g1_exp = (b_x1 ^ g0_exp) & b_x3
        g2_exp = (b_x0 ^ g1_exp) | (b_x1 ^ g0_exp)
        g3_exp = (b_x0 ^ g1_exp) & (b_x1 ^ b_x2 ^ b_x3 ^ g0_exp ^ g2_exp)
        
        y0_exp = b_x2 ^ b_x3 ^ g2_exp
        y1_exp = b_x1 ^ b_x2 ^ b_x3 ^ g0_exp ^ g2_exp
        y2_exp = b_x2 ^ g2_exp ^ g3_exp
        y3_exp = b_x0 ^ g1_exp
        
        expected_outputs = (y0_exp, y1_exp, y2_exp, y3_exp)
        
        # 3. Simulate our synthesized circuit
        # We use a dictionary to store wire values: {bitmask: boolean_value}
        wires = {1: b_x0, 2: b_x1, 4: b_x2, 8: b_x3}
        
        for step in circuit:
            op_type = step[0]
            if op_type == "NL":
                _, out, in1, in2, gate_type = step
                if gate_type == "AND":
                    wires[out] = wires[in1] & wires[in2]
                elif gate_type == "OR":
                    wires[out] = wires[in1] | wires[in2]
            elif op_type == "XOR":
                _, out, in1, in2 = step
                wires[out] = wires[in1] ^ wires[in2]
                
        # 4. Extract synthesized outputs based on their bitmasks from gift_sbox.py
        # Y0=X2^X3^G2 (Bitmask 76), Y1=... (Bitmask 94), Y2=... (Bitmask 196), Y3=... (Bitmask 33)
        # Note: We look for the exact bitmask values that define y0, y1, y2, y3
        try:
            # We calculate the target masks directly to pull them from the wire dictionary
            G0_mask = 16
            G1_mask = 32
            G2_mask = 64
            G3_mask = 128
            
            y0_mask = 4 ^ 8 ^ G2_mask
            y1_mask = 2 ^ 4 ^ 8 ^ G0_mask ^ G2_mask
            y2_mask = 4 ^ G2_mask ^ G3_mask
            y3_mask = 1 ^ G1_mask
            
            synth_outputs = (wires[y0_mask], wires[y1_mask], wires[y2_mask], wires[y3_mask])
        except KeyError:
            print(f"Error: Circuit did not complete all targets for input {i}")
            passed = False
            break

        if expected_outputs != synth_outputs:
            print(f"FAILED at input {i:04b}: Expected {expected_outputs}, Got {synth_outputs}")
            passed = False
            break

    if passed:
        print("SUCCESS: The synthesized circuit perfectly matches the original S-box truth table for all inputs!")
    else:
        print("ERROR: Functional equivalence failed.")

def main():
    print("--- Starting eRNBP Monte Carlo Framework ---")
    print("Target: GIFT-4 S-Box")
    
    RUNS = 30
    best_circuit = None
    min_xor = float('inf')
    
    print(f"Running eRNBP {RUNS} times to find the optimal circuit...")
    
    for i in range(RUNS):
        # 1. Fetch fresh data for each run
        inputs, targets, nl_gates = get_gift_data()
        
        # 2. Initialize and run the engine
        engine = ERNBPEngine(inputs, targets, nl_gates)
        circuit = engine.optimize()
        
        # 3. Count the XOR gates used
        xor_count = sum(1 for step in circuit if step[0] == "XOR")
        
        # 4. If this is the best run so far, save it
        if xor_count < min_xor:
            min_xor = xor_count
            best_circuit = circuit
            print(f"Run {i+1:<2}: New best found! {min_xor} XORs.")

    # Print the absolute best circuit using our algebraic translator
    pretty_print_circuit(best_circuit)
    
    # Print final metrics
    nl_count = sum(1 for step in best_circuit if step[0] == "NL")
    print("\n--- Final Metrics ---")
    print(f"Total XOR Gates Used:       {min_xor}")
    print(f"Total Nonlinear Gates Used: {nl_count}")

    # Run Verification
    verify_circuit(best_circuit)

if __name__ == "__main__":
    main()