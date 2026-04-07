# src/gift_sbox.py

# 1. Define base variables as unique bitmasks (powers of 2)
X0 = 1    # 00000001
X1 = 2    # 00000010
X2 = 4    # 00000100
X3 = 8    # 00001000

G0 = 16   # 00010000
G1 = 32   # 00100000
G2 = 64   # 01000000
G3 = 128  # 10000000

def get_gift_data():
    # Initial available nodes (The Base 'S')
    inputs = [X0, X1, X2, X3]
    
    # All linear targets we need to build using XORs (The Set 'Y')
    # These are r0 to r7, and y0 to y3 from the paper
    targets = [
        X0,                       # r0
        X2,                       # r1
        X1 ^ G0,                  # r2
        X3,                       # r3
        X0 ^ G1,                  # r4
        X1 ^ G0,                  # r5
        X0 ^ G1,                  # r6
        X1 ^ X2 ^ X3 ^ G0 ^ G2,   # r7
        X2 ^ X3 ^ G2,             # y0
        X1 ^ X2 ^ X3 ^ G0 ^ G2,   # y1
        X2 ^ G2 ^ G3,             # y2
        X0 ^ G1                   # y3
    ]
    
    # The prerequisites for the nonlinear gates
    # Once 'in1' and 'in2' are built, the engine will unlock 'out'
    nonlinear_gates = [
        {"out": G0, "in1": X0, "in2": X2, "type": "AND"},           
        {"out": G1, "in1": X1 ^ G0, "in2": X3, "type": "AND"},      
        {"out": G2, "in1": X0 ^ G1, "in2": X1 ^ G0, "type": "OR"},  
        {"out": G3, "in1": X0 ^ G1, "in2": X1 ^ X2 ^ X3 ^ G0 ^ G2, "type": "AND"}
    ]
    
    return inputs, targets, nonlinear_gates

# Optional: A dictionary to help us print pretty results later
name_map = {
    X0: "x0", X1: "x1", X2: "x2", X3: "x3",
    G0: "g0", G1: "g1", G2: "g2", G3: "g3"
}