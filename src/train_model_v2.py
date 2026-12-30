import pandas as pd
import pickle
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Load improved dataset
data = pd.read_csv("dataset/resistor_training_data.csv")

# Input features
X = data[[
    "nominal_resistance",
    "measured_resistance",
    "deviation_percent",
    "voltage",
    "current"
]]

# Target labels
y = data["fault"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Train model
model = DecisionTreeClassifier(random_state=42)
model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

print("CircuitIQ Improved Model Training")
print("---------------------------------")
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))
print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 2), "%")
print("\nClassification Report:")
print(classification_report(y_test, predictions))

# Save improved model
with open("resistor_model_v2.pkl", "wb") as file:
    pickle.dump(model, file)

print("Improved model saved successfully!")