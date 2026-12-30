
print("====================================")
print("   CIRCUITIQ CUSTOM RESISTOR TEST")
print("====================================")

try:
    # Get resistor details
    nominal = float(input("\nEnter expected resistance (Ohms): "))
    measured = float(input("Enter measured resistance (Ohms): "))
    tolerance = float(input("Enter tolerance (%): "))

    # Validate inputs
    if nominal <= 0 or measured <= 0:
        print("\nError: Resistance must be greater than zero.")

    elif tolerance < 0 or tolerance > 100:
        print("\nError: Tolerance must be between 0 and 100%.")

    else:
        # Calculate acceptable range
        minimum = nominal - (nominal * tolerance / 100)
        maximum = nominal + (nominal * tolerance / 100)

        print("\nRESISTOR ANALYSIS")
        print("-------------------------")

        print("Expected Resistance:", nominal, "Ohms")
        print("Measured Resistance:", measured, "Ohms")
        print("Tolerance:", tolerance, "%")
        print("Acceptable Range:", minimum, "to", maximum, "Ohms")

        # Check resistor condition
        if minimum <= measured <= maximum:
            print("\nResult: PASS")
            print("Condition: Within specified tolerance")

        else:
            print("\nResult: FAIL")
            print("Condition: Outside specified tolerance")

        print("\nCustom Resistor Testing Completed!")

except ValueError:
    print("\nError: Please enter numbers only.")
