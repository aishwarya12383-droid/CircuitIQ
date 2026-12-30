
print("====================================")
print("   CIRCUITIQ STABILITY ANALYSIS")
print("====================================")

# Simulated resistance measurements
readings = [1000, 1002, 1001, 1050, 1003, 1001]

print("\nComponent Measurements")

for i, value in enumerate(readings, start=1):
    print(f"Reading {i}: {value} Ohms")

# Calculate average
average = sum(readings) / len(readings)

# Calculate consecutive differences
differences = []

for i in range(1, len(readings)):
    difference = abs(readings[i] - readings[i - 1])
    differences.append(difference)

# Identify unusual changes
change_limit = 20

unusual_readings = []

for i, difference in enumerate(differences):
    if difference > change_limit:
        unusual_readings.append(i + 2)

print("\nStability Analysis")
print("-------------------------")

print("Average Resistance:", round(average, 2), "Ohms")
print("Maximum Consecutive Change:", max(differences), "Ohms")

if unusual_readings:
    print("Unusual reading positions:", unusual_readings)
else:
    print("No unusual changes detected.")

# Final result
if unusual_readings:
    print("\nResult: Further Inspection Required")
else:
    print("\nResult: Stable Measurements")

print("\nStability Analysis Completed!")
