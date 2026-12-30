
import pickle
import pandas as pd

with open("resistor_model_v2.pkl", "rb") as file:
    model = pickle.load(file)

nominal = float(input("Enter nominal resistance (Ohms): "))
measured = float(input("Enter measured resistance (Ohms): "))

voltage = 2.0

if nominal <= 0 or measured <= 0:
    print("Invalid resistance value.")
else:
    current = 0 if measured >= 1000000 else voltage / measured

    deviation = (
        (measured - nominal) / nominal
    ) * 100

    input_data = pd.DataFrame([[
        nominal,
        measured,
        deviation,
        voltage,
        current
    ]], columns=[
        "nominal_resistance",
        "measured_resistance",
        "deviation_percent",
        "voltage",
        "current"
    ])

    prediction = model.predict(input_data)[0]

    print("\nCircuitIQ ML Prediction")
    print("----------------------")
    print("Nominal Resistance:", nominal)
    print("Measured Resistance:", measured)
    print("Deviation:", round(deviation, 2), "%")
    print("Detected Condition:", prediction)
