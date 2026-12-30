import pickle
import pandas as pd

with open("resistor_model.pkl", "rb") as file:
    model = pickle.load(file)

new_reading = pd.DataFrame(
    [[2.0, 0.0016, 1250]],
    columns=["voltage", "current", "resistance"]
)

prediction = model.predict(new_reading)

print("CircuitIQ Fault Detection Result")
print("--------------------------------")
print("Input readings:")
print(new_reading)
print("\nPredicted Condition:", prediction[0])