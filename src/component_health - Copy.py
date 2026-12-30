
print("====================================")
print("    CIRCUITIQ COMPONENT HEALTH")
print("====================================")

# Simulated resistance readings
readings = [1000, 1002, 1001, 1003, 1001]

print("\nComponent Measurements")

for i, value in enumerate(readings, start=1):
    print(f"Reading {i}: {value} Ohms")

# Calculate average resistance
average = sum(readings) / len(readings)

# Calculate measurement variation
variation = max(readings) - min(readings)

# Calculate illustrative health score
maximum_allowed_variation = 50

health_score = 100 - (
    variation / maximum_allowed_variation * 100
)

# Keep score between 0 and 100
health_score = max(0, min(100, health_score))

print("\nComponent Health Analysis")
print("-------------------------")

print("Average Resistance:", round(average, 2), "Ohms")
print("Measurement Variation:", variation, "Ohms")
print("Component Health Score:", round(health_score, 2), "/ 100")

# Health classification
if health_score >= 90:
    condition = "Excellent"
elif health_score >= 70:
    condition = "Good"
elif health_score >= 50:
    condition = "Moderate"
else:
    condition = "Poor"

print("Health Condition:", condition)

if health_score < 50:
    print("Recommendation: Further Inspection Required")
else:
    print("Recommendation: Continue Testing Normally")

print("\nComponent Health Analysis Completed!")
