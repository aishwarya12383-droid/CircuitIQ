import pandas as pd
from sklearn.tree import DecisionTreeClassifier
import pickle

# Load the dataset
data = pd.read_csv("dataset/resistor_data.csv")

# Separate input features and output labels
X = data[["voltage", "current", "resistance"]]
y = data["fault"]

# Create the Decision Tree model
model = DecisionTreeClassifier(random_state=42)

# Train the model
model.fit(X, y)

# Save the trained model
with open("resistor_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("CircuitIQ model trained successfully!")
print("Fault categories:", model.classes_)