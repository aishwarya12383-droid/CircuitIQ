
import pandas as pd

data = pd.read_csv("dataset/resistor_data.csv")

print("Resistor fault distribution:")
print(data["fault"].value_counts())

print("\nAverage resistance for each condition:")
print(data.groupby("fault")["resistance"].mean())
