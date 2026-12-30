
import pandas as pd

print("====================================")
print("   CIRCUITIQ ADAPTIVE TESTING")
print("====================================")

# Simulated measurements from one resistor
readings = [1000, 1005, 998]

print("\nInitial component testing...")

for i, value in enumerate(readings, start=1):
    print(f"Test {i}: {value} Ohms")

# Calculate average resistance
average = sum(readings) / len(readings)

# Calculate difference between highest and lowest readings
variation = max(readings) - min(readings)

print("\nAdaptive Testing Analysis")
print("-------------------------")

print("Average Resistance:", round(average, 2), "Ohms")
print("Reading Variation:", variation, "Ohms")

# Stability analysis (illustrative threshold)
if variation <= 10:
    stability = "Stable"
else:
    stability = "Unstable"

print("Component Stability:", stability)

# Final result for this demonstration
if 900 <= average <= 1100 and stability == "Stable":
    result = "Normal"
else:
    result = "Requires Further Inspection"

print("\nFinal Component Result:", result)
print("\nAdaptive testing completed!")
