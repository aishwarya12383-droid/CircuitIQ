
import streamlit as st
import pandas as pd
import os

st.set_page_config(
    page_title="CircuitIQ Dashboard",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ CircuitIQ")
st.subheader("AI-Based Intelligent Electronic Component Fault Detection")
st.caption("Smart Resistor Testing and Fault Analysis System")

st.divider()

file_path = "dataset/circuitiq_history.csv"

if os.path.exists(file_path):

    data = pd.read_csv(file_path)

    if not data.empty:

        # Testing statistics
        total = len(data)

        normal = (data["Detected Condition"] == "Normal").sum()
        open_fault = (data["Detected Condition"] == "Open").sum()
        short_fault = (data["Detected Condition"] == "Short").sum()
        drift = (data["Detected Condition"] == "Drift").sum()
        unknown = (data["Detected Condition"] == "Unknown").sum()

        faulty = open_fault + short_fault + drift

        pass_count = (data["Test Result"] == "PASS").sum()
        fail_count = (data["Test Result"] == "FAIL").sum()

        # Overview
        st.header("📊 Testing Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Tests", total)
        col2.metric("Normal Components", normal)
        col3.metric("Faulty Components", faulty)
        col4.metric("Unknown Readings", unknown)

        st.divider()

        # Fault distribution
        st.header("🔍 Fault Detection Summary")

        summary = pd.DataFrame({
            "Condition": ["Normal", "Open", "Short", "Drift"],
            "Count": [normal, open_fault, short_fault, drift]
        })

        st.bar_chart(
            summary.set_index("Condition")
        )

        st.divider()

        # Test performance
        st.header("📈 Test Performance")

        col1, col2 = st.columns(2)

        col1.metric("PASS Tests", pass_count)
        col2.metric("FAIL Tests", fail_count)

        st.divider()

        # Latest test
        st.header("🕒 Latest Component Test")

        latest = data.tail(1)

        st.dataframe(
            latest,
            width="stretch",
            hide_index=True
        )

        st.divider()

        # Resistance analysis
        st.header("⚡ Resistance Analysis")

        if "Nominal Resistance" in data.columns:

            st.dataframe(
                data[[
                    "Nominal Resistance",
                    "Measured Resistance",
                    "Tolerance (%)",
                    "Deviation (%)",
                    "Detected Condition",
                    "Test Result"
                ]],
                width="stretch",
                hide_index=True
            )

        else:
            st.info(
                "Detailed resistance analysis will appear "
                "for newly recorded tests."
            )

        st.divider()

        # Complete history
        st.header("📋 Complete Testing History")

        st.dataframe(
            data,
            width="stretch",
            hide_index=True
        )

    else:
        st.warning("Testing history is empty.")

else:
    st.warning(
        "No testing history found. Run an automatic test first."
    )

st.divider()

st.caption(
    "CircuitIQ | AI-Based Component Fault Detection | Prototype Version"
)

st.caption(
    "Current measurements and predictions are based on simulated data."
)
