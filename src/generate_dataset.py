
import pandas as pd
import random
import os

random.seed(42)

data = []

nominal_values = [100, 220, 330, 470, 1000, 2200, 4700]

for nominal in nominal_values:

    # Normal resistors
    for _ in range(100):
        measured = nominal * random.uniform(0.96, 1.04)
        data.append([nominal, measured, "Normal"])

    # Resistance drift
    for _ in range(100):
        measured = nominal * random.choice([
            random.uniform(1.10, 1.40),
            random.uniform(0.60, 0.90)
        ])
        data.append([nominal, measured, "Drift"])

    # Short circuit
    for _ in range(100):
        measured = random.uniform(0.1, 5)
        data.append([nominal, measured, "Short"])

    # Open circuit
    for _ in range(100):
        measured = 1000000
        data.append([nominal, measured, "Open"])

df = pd.DataFrame(
    data,
    columns=["nominal_resistance", "measured_resistance", "fault"]
)

df["deviation_percent"] = (
    (df["measured_resistance"] - df["nominal_resistance"])
    / df["nominal_resistance"] * 100
)

df["voltage"] = 2.0

df["current"] = df.apply(
    lambda row: 0 if row["fault"] == "Open"
    else row["voltage"] / row["measured_resistance"],
    axis=1
)

os.makedirs("dataset", exist_ok=True)

df.to_csv("dataset/resistor_training_data.csv", index=False)

print("CircuitIQ Dataset Generated!")
print("Total Records:", len(df))
print("\nFault Distribution:")
print(df["fault"].value_counts())
print("\nDataset saved successfully!")
