from navigation import show_navigation

import streamlit as st
from firebase_config import db
from datetime import datetime
import uuid
from common_style import apply_common_style

st.set_page_config(
    page_title="Citizen Tax Calculator",
    page_icon="🧮",
    layout="centered"
)

apply_common_style()

st.title("🧮 House Tax Calculator")
st.write("Calculate and save your estimated annual house tax.")

# Citizen login verification
if not st.session_state.get("logged_in", False):
    st.warning("Please log in as a citizen first.")
    st.stop()

citizen_uid = st.session_state.get("citizen_uid")

if not citizen_uid:
    st.error("Citizen session not found. Please log in again.")
    st.stop()

# Load Admin configured tax rates
try:
    config_doc = (
        db.collection("tax_configuration")
        .document("rates")
        .get()
    )

    if not config_doc.exists:
        st.error("Admin has not configured tax rates yet.")
        st.stop()

    rates = config_doc.to_dict()

except Exception as e:
    st.error("Unable to load tax rates.")
    st.caption(str(e))
    st.stop()

# Load citizen properties
try:
    property_docs = list(
        db.collection("properties")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

except Exception as e:
    st.error("Unable to load properties.")
    st.caption(str(e))
    st.stop()

if not property_docs:
    st.info("Please register a property before calculating tax.")
    st.stop()

# Prepare property list
properties = {}

for doc in property_docs:
    prop = doc.to_dict()
    pid = prop.get("pid", "Unknown PID")

    label = f"{pid} - {prop.get('city', '')}"
    properties[label] = prop

# Property selection
st.subheader("Select Your Property")

selected_label = st.selectbox(
    "Registered Property",
    list(properties.keys())
)

selected_property = properties[selected_label]

pid = selected_property.get("pid", "Unknown")
property_type = selected_property.get("property_type", "Residential")

try:
    area = float(selected_property.get("area_sqft", 0))
    rate = float(rates[property_type])

except (ValueError, TypeError, KeyError):
    st.error("Invalid property area or missing tax rate.")
    st.stop()

if area <= 0:
    st.error("Property area must be greater than zero.")
    st.stop()

# Calculate tax
estimated_tax = area * rate

st.divider()

st.subheader("📋 Property Details")

st.write("**Property ID:**", pid)
st.write("**Property Type:**", property_type)
st.write("**Property Area:**", f"{area:,.0f} sq. ft.")
st.write("**Tax Rate:**", f"₹{rate:,.2f} per sq. ft.")

st.divider()

st.subheader("💰 Tax Calculation")

st.metric(
    label="Estimated Annual House Tax",
    value=f"₹{estimated_tax:,.2f}"
)

st.info(
    f"Calculation: {area:,.0f} × ₹{rate:,.2f} = ₹{estimated_tax:,.2f}"
)

st.warning(
    "This is a demonstration estimate based on sample rates. "
    "It is not an official municipal tax demand or payment confirmation."
)

st.divider()

# Save calculation to Firestore
st.subheader("💾 Save Tax Calculation")

st.write(
    "Click the button below to save this calculation "
    "to your citizen account."
)

if st.button(
    "💾 Save Tax Calculation",
    type="primary",
    use_container_width=True
):

    calculation_id = str(uuid.uuid4())

    calculation_data = {
        "calculation_id": calculation_id,
        "citizen_uid": citizen_uid,
        "pid": pid,
        "property_type": property_type,
        "area_sqft": area,
        "rate_per_sqft": rate,
        "estimated_tax": estimated_tax,
        "created_at": datetime.now().isoformat(),
        "status": "Estimated - Not Paid"
    }

    try:
        db.collection("tax_calculations").document(
            calculation_id
        ).set(calculation_data)

        st.success("Tax calculation saved successfully!")

        st.write("**Calculation ID:**", calculation_id)
        st.write("**Saved Amount:**", f"₹{estimated_tax:,.2f}")

    except Exception as e:
        st.error("Unable to save tax calculation.")
        st.caption(str(e))

st.divider()

if st.button(
    "Back to Citizen Dashboard",
    use_container_width=True
):
    st.switch_page("pages/19_Citizen_Dashboard.py")

# COMMON PAGE NAVIGATION
show_navigation("pages/23_Citizen_Tax_Calculator.py")
