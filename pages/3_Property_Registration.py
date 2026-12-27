from navigation import show_navigation

import streamlit as st
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Property Registration",
    page_icon="🏠",
    layout="centered"
)

apply_common_style()

st.title("🏠 Property Registration")
st.write("Register your property in Digital House Tax Saathi.")

# Check citizen login
if not st.session_state.get("logged_in", False):
    st.warning("Please log in using Citizen Login before registering a property.")
    st.stop()

citizen_uid = st.session_state.get("citizen_uid")

if not citizen_uid:
    st.error("Citizen account not found. Please log in again.")
    st.stop()

st.info(
    "Keep your municipal property tax document ready "
    "to enter the correct Property ID (PID)."
)

with st.form("property_registration"):

    st.subheader("Property Owner Details")

    owner_name = st.text_input("Property Owner Name")
    mobile = st.text_input("Mobile Number")

    st.subheader("Property Details")

    pid = st.text_input("Property ID (PID)")
    address = st.text_area("Property Address")
    city = st.text_input("City")
    
    property_type = st.selectbox(
        "Property Type",
        ["Residential", "Commercial", "Industrial", "Other"]
    )

    area = st.number_input(
        "Property Area (in square feet)",
        min_value=1,
        step=1
    )

    submit = st.form_submit_button(
        "Register Property",
        use_container_width=True
    )

    if submit:

        if not all([
            owner_name.strip(),
            mobile.strip(),
            pid.strip(),
            address.strip(),
            city.strip()
        ]):
            st.error("Please fill in all required fields.")

        elif not mobile.isdigit() or len(mobile) != 10:
            st.error("Enter a valid 10-digit mobile number.")

        else:
            try:
                property_data = {
                    "citizen_uid": citizen_uid,
                    "owner_name": owner_name.strip(),
                    "mobile": mobile.strip(),
                    "pid": pid.strip(),
                    "address": address.strip(),
                    "city": city.strip(),
                    "property_type": property_type,
                    "area_sqft": area,
                    "status": "Pending Verification"
                }

                doc_ref = db.collection("properties").add(
                    property_data
                )

                st.success("Property registered successfully!")
                st.write("Property Record ID:", doc_ref[1].id)
                st.info(
                    "Your property details have been saved. "
                    "Municipal verification is still required."
                )

            except Exception as e:
                st.error("Unable to save property details.")
                st.caption(str(e))

# COMMON PAGE NAVIGATION
show_navigation("pages/3_Property_Registration.py")
