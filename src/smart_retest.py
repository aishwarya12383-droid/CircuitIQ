
print("====================================")
print("     CIRCUITIQ SMART RETESTING")
print("====================================")

# Simulated initial measurements
readings = [1000, 1015, 980]

print("\nInitial Testing")
for i, value in enumerate(readings, start=1):
    print(f"Reading {i}: {value} Ohms")

# Stability threshold (temporary demonstration value)
stability_limit = 10

# Check stability
variation = max(readings) - min(readings)

print("\nInitial Variation:", variation, "Ohms")

# Adaptive retesting
if variation > stability_limit:

    print("\nUnstable readings detected!")
    print("Starting additional tests...")

    # Additional simulated measurements
    extra_readings = [1002, 1001, 1003]

    for i, value in enumerate(extra_readings, start=4):
        print(f"Reading {i}: {value} Ohms")

    readings.extend(extra_readings)

# Final analysis
average = sum(readings) / len(readings)
final_variation = max(readings) - min(readings)

print("\nFinal Analysis")
print("-------------------------")
print("Total Measurements:", len(readings))
print("Average Resistance:", round(average, 2), "Ohms")
print("Final Variation:", final_variation, "Ohms")

if final_variation <= stability_limit:
    print("Stability: Stable")
    print("Result: Normal")
else:
    print("Stability: Unstable")
    print("Result: Requires Further Inspection")

print("\nSmart Retesting Completed!")
