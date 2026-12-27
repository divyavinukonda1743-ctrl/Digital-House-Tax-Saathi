from navigation import show_navigation

import streamlit as st
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Citizen Profile",
    page_icon="👤",
    layout="centered"
)

apply_common_style()

st.title("👤 My Citizen Profile")

if not st.session_state.get("logged_in", False):
    st.warning("Please log in first.")
    st.stop()

citizen_uid = st.session_state.get("citizen_uid")

if not citizen_uid:
    st.error("Citizen session not found. Please log in again.")
    st.stop()

try:
    doc = db.collection("citizens").document(citizen_uid).get()

    if not doc.exists:
        st.error("Citizen profile not found.")
        st.stop()

    citizen = doc.to_dict()

except Exception as e:
    st.error("Unable to load your profile.")
    st.caption(str(e))
    st.stop()

st.subheader("Personal Information")

with st.form("edit_citizen_profile"):

    full_name = st.text_input(
        "Full Name",
        value=citizen.get("full_name", "")
    )

    email = st.text_input(
        "Email Address",
        value=citizen.get("email", ""),
        disabled=True
    )

    mobile = st.text_input(
        "Mobile Number",
        value=citizen.get("mobile", "")
    )

    st.text_input(
        "Citizen ID",
        value=citizen_uid,
        disabled=True
    )

    submit = st.form_submit_button(
        "Update Profile",
        use_container_width=True
    )

if submit:

    if not full_name.strip():
        st.error("Please enter your full name.")

    elif not mobile.isdigit() or len(mobile) != 10:
        st.error("Enter a valid 10-digit mobile number.")

    else:
        try:
            db.collection("citizens").document(citizen_uid).update({
                "full_name": full_name.strip(),
                "mobile": mobile.strip()
            })

            st.success("Profile updated successfully!")
            st.rerun()

        except Exception as e:
            st.error("Unable to update your profile.")
            st.caption(str(e))

st.divider()

if st.button("Back to Citizen Dashboard", use_container_width=True):
    st.switch_page("pages/19_Citizen_Dashboard.py")

# COMMON PAGE NAVIGATION
show_navigation("pages/20_Citizen_Profile.py")
