import serial
import time
import csv
import os
from datetime import datetime

PORT = "COM3"
BAUD_RATE = 115200
FILE_PATH = "dataset/esp32_sensor_data.csv"

os.makedirs("dataset", exist_ok=True)

esp32 = serial.Serial(PORT, BAUD_RATE, timeout=1)
time.sleep(2)

print("====================================")
print(" CIRCUITIQ V-I DATA LOGGER")
print("====================================")
print("Saving voltage, current and resistance...\n")

with open(FILE_PATH, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Date and Time",
        "Voltage (V)",
        "Current (mA)",
        "Sensor Reading"
    ])

    try:
        while True:
            data = esp32.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            if data.startswith("Sensor Value:"):
                resistance = float(data.split(":", 1)[1].strip())

                # Estimated values using 3.3V supply
                voltage = 3.3 * resistance / (1200 + resistance)
                current = (3.3 / (1200 + resistance)) * 1000

                timestamp = datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                writer.writerow([
                    timestamp,
                    round(voltage, 4),
                    round(current, 4),
                    round(resistance, 2)
                ])

                file.flush()

                print(
                    f"Voltage: {voltage:.4f} V | "
                    f"Current: {current:.4f} mA | "
                    f"Resistance: {resistance:.2f} Ω"
                )

    except KeyboardInterrupt:
        print("\nCircuitIQ data logging stopped.")

    finally:
        esp32.close()