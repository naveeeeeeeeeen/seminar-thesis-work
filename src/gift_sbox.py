# src/gift_sbox.py

# Bitmask representation
# We need 8 bits because there are 4 inputs (x0..x3) and 4 gate outputs (g0..g3)
X0, X1, X2, X3 = 1, 2, 4, 8       # 00000001, 00000010, 00000100, 00001000
G0, G1, G2, G3 = 16, 32, 64, 128  # 00010000, 00100000, 01000000, 10000000

# Extracted targets from Table 1 (Right Column)
R0 = X0
R1 = X2
R2 = X1 ^ G0
R3 = X3
R4 = X0 ^ G1
R5 = X1 ^ G0
R6 = X0 ^ G1
R7 = X1 ^ X2 ^ X3 ^ G0 ^ G2

# Final Outputs
Y0 = X2 ^ X3 ^ G2
Y1 = X1 ^ X2 ^ X3 ^ G0 ^ G2
Y2 = X2 ^ G2 ^ G3
Y3 = X0 ^ G1

def get_gift_config():
    inputs = [X0, X1, X2, X3]
    
    targets = [
        R0, R1, R2, R3, R4, R5, R6, R7,
        Y0, Y1, Y2, Y3
    ]
    
    nonlinear_gates = [
        {'output': G0, 'inputs': (R0, R1), 'type': 'AND'},
        {'output': G1, 'inputs': (R2, R3), 'type': 'AND'},
        {'output': G2, 'inputs': (R4, R5), 'type': 'OR'},
        {'output': G3, 'inputs': (R6, R7), 'type': 'AND'}
    ]
    
    return inputs, targets, nonlinear_gates