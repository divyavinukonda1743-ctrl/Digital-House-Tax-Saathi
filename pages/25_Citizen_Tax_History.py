from navigation import show_navigation

import streamlit as st
import pandas as pd
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="My Tax History",
    page_icon="📜",
    layout="wide"
)

apply_common_style()

st.title("📜 My Tax Calculation History")
st.write("View all your saved house tax estimates.")

# Check citizen login
if not st.session_state.get("logged_in", False):
    st.warning("Please log in as a citizen first.")
    st.stop()

citizen_uid = st.session_state.get("citizen_uid")

if not citizen_uid:
    st.error("Citizen information not found. Please log in again.")
    st.stop()

# Retrieve tax calculations
try:
    records = list(
        db.collection("tax_calculations")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

except Exception as e:
    st.error("Unable to load tax history.")
    st.caption(str(e))
    st.stop()

# Convert records into a list
history = []

for doc in records:
    data = doc.to_dict()

    history.append({
        "Calculation ID": data.get("calculation_id", doc.id),
        "Property ID": data.get("pid", "N/A"),
        "Property Type": data.get("property_type", "N/A"),
        "Area (sq ft)": data.get("area_sqft", 0),
        "Rate per sq ft": data.get("rate_per_sqft", 0),
        "Estimated Tax (₹)": data.get("estimated_tax", 0),
        "Calculation Date": data.get("created_at", "N/A"),
        "Status": data.get("status", "Estimated - Not Paid")
    })

# Sort newest first
history.sort(
    key=lambda item: str(item["Calculation Date"]),
    reverse=True
)

st.divider()

# Summary
st.subheader("📊 Tax History Summary")

total_records = len(history)

total_tax = sum(
    float(item["Estimated Tax (₹)"] or 0)
    for item in history
)

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Saved Estimates", total_records)

with col2:
    st.metric("Total Estimated Tax", f"₹{total_tax:,.2f}")

st.divider()

# Display history
st.subheader("📋 Your Saved Tax Records")

if history:

    df = pd.DataFrame(history)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # Download history
    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Tax History",
        data=csv_data,
        file_name="my_tax_calculation_history.csv",
        mime="text/csv"
    )

    st.divider()

    # Individual record details
    st.subheader("🔍 View Individual Calculation")

    selected_id = st.selectbox(
        "Select Property ID",
        options=[
            item["Calculation ID"]
            for item in history
        ]
    )

    selected_record = next(
        item for item in history
        if item["Calculation ID"] == selected_id
    )

    st.write("**Property ID:**", selected_record["Property ID"])
    st.write("**Property Type:**", selected_record["Property Type"])
    st.write("**Area:**", selected_record["Area (sq ft)"], "sq ft")
    st.write("**Rate:**", selected_record["Rate per sq ft"])
    st.write(
        "**Estimated Tax:**",
        f"₹{float(selected_record['Estimated Tax (₹)'] or 0):,.2f}"
    )
    st.write("**Calculation Date:**", selected_record["Calculation Date"])
    st.write("**Status:**", selected_record["Status"])

else:
    st.info(
        "No tax calculations found. Please calculate and save your tax estimate first."
    )

st.caption(
    "Note: These are illustrative tax estimates, not official municipal tax demands or confirmed payments."
)

st.divider()

# Back to dashboard
if st.button("⬅️ Back to Citizen Dashboard"):
    st.switch_page("pages/19_Citizen_Dashboard.py")

# COMMON PAGE NAVIGATION
show_navigation("pages/25_Citizen_Tax_History.py")
