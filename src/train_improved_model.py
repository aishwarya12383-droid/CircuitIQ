
import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Load dataset
data = pd.read_csv("dataset/resistor_training_data.csv")

# Select input features
features = [
    "nominal_resistance",
    "measured_resistance",
    "deviation_percent",
    "voltage",
    "current"
]

X = data[features]
y = data["fault"]

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Train Random Forest model
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("====================================")
print(" CIRCUITIQ IMPROVED ML MODEL")
print("====================================")

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nModel Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

# Save improved model
with open("resistor_model_v2.pkl", "wb") as file:
    pickle.dump(model, file)

print("\nImproved model saved successfully!")
