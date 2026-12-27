from navigation import show_navigation

import streamlit as st
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="House Tax Details",
    page_icon="💰",
    layout="centered"
)

apply_common_style()

st.title("💰 House Tax Details")
st.write("View your registered property information.")

# Check login
if not st.session_state.get("logged_in", False):
    st.warning("Please log in first.")
    st.stop()

citizen_uid = st.session_state.get("citizen_uid")

if not citizen_uid:
    st.error("Citizen account not found. Please log in again.")
    st.stop()

# Retrieve citizen properties
try:
    property_docs = (
        db.collection("properties")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

    properties = []

    for doc in property_docs:
        data = doc.to_dict()
        data["document_id"] = doc.id
        properties.append(data)

except Exception as e:
    st.error("Unable to retrieve property details.")
    st.caption(str(e))
    st.stop()

if not properties:
    st.warning("No registered properties found.")
    st.info("Please register your property first.")
    st.stop()

# Select property
property_options = {
    f"{p.get('pid', 'Unknown PID')} - {p.get('address', '')}": p
    for p in properties
}

selected_label = st.selectbox(
    "Select your property",
    list(property_options.keys())
)

selected_property = property_options[selected_label]

st.divider()

st.subheader("Property Information")

st.write("Owner Name:", selected_property.get("owner_name", ""))
st.write("Property ID:", selected_property.get("pid", ""))
st.write("Address:", selected_property.get("address", ""))
st.write("City:", selected_property.get("city", ""))
st.write("Property Type:", selected_property.get("property_type", ""))
st.write("Area:", selected_property.get("area_sqft", ""), "sq. ft.")

st.divider()

st.subheader("House Tax Information")

st.info(
    "The following tax amounts are demonstration values. "
    "They are not verified municipal dues."
)

col1, col2, col3 = st.columns(3)

col1.metric("Total Tax", "₹5,000")
col2.metric("Paid Amount", "₹2,000")
col3.metric("Pending Amount", "₹3,000")

st.write("**Demo Due Date:** 31 March 2027")
st.write("**Payment Status:** Partially Paid")

st.divider()

st.subheader("Previous Payment History")

st.dataframe(
    [
        {
            "Payment Date": "10-Apr-2026",
            "Amount": "₹2,000",
            "Status": "Demo Payment"
        }
    ],
    use_container_width=True
)

# COMMON PAGE NAVIGATION
show_navigation("pages/4_House_Tax_Details.py")
