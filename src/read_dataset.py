
import pandas as pd

# Read our resistor dataset
data = pd.read_csv("dataset/resistor_data.csv")

# Display all the readings
print(data)

# Display the number of samples
print("\nTotal samples:", len(data))

# Display the fault categories
print("\nFault categories:")
print(data["fault"].unique())
