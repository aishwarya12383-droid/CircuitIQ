import pandas as pd
from datetime import datetime

# Sample test reading
voltage = 2.0
current = 0.002
resistance = 1000
condition = "Normal"

# Decide test result
if condition == "Normal":
    result = "PASS"
elif condition == "Unknown":
    result = "UNKNOWN"
else:
    result = "FAIL"

# Create test report
report = {
    "Date and Time": [datetime.now()],
    "Voltage (V)": [voltage],
    "Current (A)": [current],
    "Resistance (Ohms)": [resistance],
    "Detected Condition": [condition],
    "Test Result": [result]
}

data = pd.DataFrame(report)

# Save report
data.to_csv("dataset/test_history.csv", mode="a",
            header=not __import__("os").path.exists("dataset/test_history.csv"),
            index=False)

print("CircuitIQ Test Report")
print("---------------------")
print(data.to_string(index=False))
print("\nReport saved successfully!")