import pickle
import pandas as pd
import os
import time
from datetime import datetime

# LOAD ML MODEL
with open("resistor_model_v2.pkl", "rb") as file:
    model = pickle.load(file)

# CONFIGURATION
NOMINAL_RESISTANCE = 2700.0
VOLTAGE = 2.0

SENSOR_FILE = "dataset/esp32_sensor_data.csv"
OUTPUT_FILE = "dataset/circuitiq_live_predictions.csv"

print("======================================")
print(" CIRCUITIQ AUTOMATIC FAULT DETECTION")
print("======================================")
print("Reference Resistance:", NOMINAL_RESISTANCE, "Ohms")
print("Waiting for ESP32 readings...\n")

# Create output file if needed
if not os.path.exists(OUTPUT_FILE):
    pd.DataFrame(columns=[
        "Date and Time",
        "Nominal Resistance",
        "Measured Resistance",
        "Deviation (%)",
        "Detected Condition"
    ]).to_csv(OUTPUT_FILE, index=False)

# Start from current number of readings
if os.path.exists(SENSOR_FILE):
    initial_data = pd.read_csv(SENSOR_FILE)
    last_processed = len(initial_data)
else:
    last_processed = 0

while True:
    try:
        if not os.path.exists(SENSOR_FILE):
            time.sleep(1)
            continue

        sensor_data = pd.read_csv(SENSOR_FILE)

        if len(sensor_data) > last_processed:

            new_readings = sensor_data.iloc[last_processed:]
            last_processed = len(sensor_data)

            for _, row in new_readings.iterrows():

                measured = pd.to_numeric(
                    row["Sensor Reading"], errors="coerce"
                )

                if pd.isna(measured) or measured <= 0:
                    print("Invalid sensor reading. Skipped.")
                    continue

                deviation = (
                    (measured - NOMINAL_RESISTANCE)
                    / NOMINAL_RESISTANCE
                ) * 100

                current = VOLTAGE / measured

                input_data = pd.DataFrame([[
                    NOMINAL_RESISTANCE,
                    measured,
                    deviation,
                    VOLTAGE,
                    current
                ]], columns=[
                    "nominal_resistance",
                    "measured_resistance",
                    "deviation_percent",
                    "voltage",
                    "current"
                ])

                prediction = model.predict(input_data)[0]

                print("--------------------------------")
                print("Measured Resistance:", round(measured, 2), "Ohms")
                print("Deviation:", round(deviation, 2), "%")
                print("Detected Condition:", prediction)
                print("--------------------------------")

                result = pd.DataFrame([{
                    "Date and Time": datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    "Nominal Resistance": NOMINAL_RESISTANCE,
                    "Measured Resistance": measured,
                    "Deviation (%)": round(deviation, 2),
                    "Detected Condition": prediction
                }])

                result.to_csv(
                    OUTPUT_FILE,
                    mode="a",
                    header=False,
                    index=False
                )

        time.sleep(1)

    except KeyboardInterrupt:
        print("\nCircuitIQ ML Detection Stopped.")
        break

    except Exception as error:
        print("Error:", error)
        time.sleep(2)