import serial
import csv
import time
from datetime import datetime

esp32 = serial.Serial('COM3', 115200, timeout=1)

time.sleep(2)

with open('esp32_sensor_data.csv', 'a', newline='') as file:
    writer = csv.writer(file)

    if file.tell() == 0:
        writer.writerow(['Timestamp', 'Sensor Value'])

    print("CircuitIQ Data Logger Started")
    print("Collecting ESP32 readings...")

    try:
        while True:
            data = esp32.readline().decode('utf-8').strip()

            if data.startswith("Sensor Value:"):
                value = data.split(":")[1].strip()

                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                writer.writerow([timestamp, value])
                file.flush()

                print(timestamp, value)

    except KeyboardInterrupt:
        print("\nData logging stopped.")

    finally:
        esp32.close()