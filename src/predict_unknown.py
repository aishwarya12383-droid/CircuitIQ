import pandas as pd

new_reading = pd.DataFrame(
    [[2.0, 0.003, 700]],
    columns=["voltage", "current", "resistance"]
)

resistance = new_reading["resistance"].iloc[0]

if resistance < 100:
    result = "Short"

elif 900 <= resistance <= 1100:
    result = "Normal"

elif 1150 <= resistance <= 1350:
    result = "Drift"

elif resistance > 900000:
    result = "Open"

else:
    result = "Unknown"

print("CircuitIQ Intelligent Fault Detection")
print("-------------------------------------")
print("Input readings:")
print(new_reading)
print("\nPredicted Condition:", result)