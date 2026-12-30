
import pickle
import pandas as pd
import os
from datetime import datetime

print("========================================")
print("       CIRCUITIQ INTELLIGENT ENGINE")
print("========================================")

try:
    # 1. Get resistor details
    nominal = float(input("\nEnter expected resistance (Ohms): "))
    measured = float(input("Enter measured resistance (Ohms): "))
    tolerance = float(input("Enter tolerance (%): "))

    # 2. Validate inputs
    if nominal <= 0 or measured <= 0:
        print("\nError: Resistance must be greater than zero.")
        raise SystemExit

    if tolerance < 0 or tolerance > 100:
        print("\nError: Tolerance must be between 0 and 100%.")
        raise SystemExit

    # 3. Tolerance analysis
    minimum = nominal * (1 - tolerance / 100)
    maximum = nominal * (1 + tolerance / 100)

    print("\n1. RESISTOR ANALYSIS")
    print("Expected Resistance:", nominal, "Ohms")
    print("Measured Resistance:", measured, "Ohms")
    print("Acceptable Range:", minimum, "to", maximum, "Ohms")

    if minimum <= measured <= maximum:
        tolerance_result = "PASS"
    else:
        tolerance_result = "FAIL"

    print("Tolerance Result:", tolerance_result)

    # 4. Electrical calculations (simulated)
    voltage = 2.0

    if measured >= 1000000:
        current = 0
    else:
        current = voltage / measured

    deviation = ((measured - nominal) / nominal) * 100

    # 5. Improved ML fault detection
    with open("resistor_model_v2.pkl", "rb") as file:
        model = pickle.load(file)

    input_data = pd.DataFrame(
        [[nominal, measured, deviation, voltage, current]],
        columns=[
            "nominal_resistance",
            "measured_resistance",
            "deviation_percent",
            "voltage",
            "current"
        ]
    )

    prediction = model.predict(input_data)[0]

    print("\n2. ML FAULT DETECTION")
    print("Detected Condition:", prediction)

    # 6. Stability analysis (simulated)
    readings = [measured, measured + 2, measured + 1]

    average = sum(readings) / len(readings)
    variation = max(readings) - min(readings)

    print("\n3. STABILITY ANALYSIS")

    for i, value in enumerate(readings, start=1):
        print(f"Reading {i}: {value} Ohms")

    print("Average Resistance:", round(average, 2), "Ohms")
    print("Measurement Variation:", variation, "Ohms")

    stability = "Stable" if variation <= 10 else "Unstable"
    print("Stability:", stability)

    # 7. Final decision
    if (
        tolerance_result == "PASS"
        and prediction == "Normal"
        and stability == "Stable"
    ):
        result = "PASS"
    else:
        result = "FAIL"

    print("\n4. FINAL RESULT")
    print("ML Classification:", prediction)
    print("Tolerance Check:", tolerance_result)
    print("Stability:", stability)
    print("Final Result:", result)

    # 8. Save test report
    report = {
        "Date and Time": datetime.now(),
        "Nominal Resistance": nominal,
        "Measured Resistance": measured,
        "Tolerance (%)": tolerance,
        "Deviation (%)": round(deviation, 2),
        "Voltage": voltage,
        "Current": current,
        "Detected Condition": prediction,
        "Test Result": result
    }

    os.makedirs("dataset", exist_ok=True)

    file_path = "dataset/circuitiq_history.csv"

    new_data = pd.DataFrame([report])

    if os.path.exists(file_path):
        old_data = pd.read_csv(file_path)
        new_data = pd.concat(
            [old_data, new_data],
            ignore_index=True
        )

    new_data.to_csv(file_path, index=False)

    print("\nTest report saved successfully!")
    print("\nCIRCUITIQ TESTING COMPLETED!")

except ValueError:
    print("\nError: Please enter valid numerical values.")

except FileNotFoundError:
    print("\nError: Improved ML model not found.")
    print("Run: python src/train_improved_model.py")

