import pickle
import pandas as pd
import os
from datetime import datetime

# Load trained ML model
with open("resistor_model.pkl", "rb") as file:
    model = pickle.load(file)

# Enter resistor readings
voltage = 2.0
current = 0.002
resistance = 1000

# Prepare input for ML model
reading = pd.DataFrame(
    [[voltage, current, resistance]],
    columns=["voltage", "current", "resistance"]
)

# Predict resistor condition
prediction = model.predict(reading)[0]

# Determine test result
if prediction == "Normal":
    result = "PASS"
else:
    result = "FAIL"

# Create report
report = pd.DataFrame([{
    "Date and Time": datetime.now(),
    "Voltage": voltage,
    "Current": current,
    "Resistance": resistance,
    "Detected Condition": prediction,
    "Test Result": result
}])

# Save report
file_path = "dataset/circuitiq_history.csv"


report.to_csv(
    file_path,
    mode="a",
    header=not os.path.exists(file_path),
    index=False
)

# Display result
print("===== CIRCUITIQ AUTOMATIC TEST =====")
print("Voltage:", voltage, "V")
print("Current:", current, "A")
print("Resistance:", resistance, "Ohms")
print("Detected Condition:", prediction)
print("Test Result:", result)
print("\nTest report saved successfully!")