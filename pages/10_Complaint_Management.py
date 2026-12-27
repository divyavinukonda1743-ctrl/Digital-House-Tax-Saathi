from navigation import show_navigation

import streamlit as st
import uuid
from datetime import datetime
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Complaint Management",
    page_icon="📢",
    layout="centered"
)

apply_common_style()

st.title("📢 Complaint Management")
st.write("Submit and track your house tax complaints.")

if not st.session_state.get("logged_in", False):
    st.warning("Please log in first.")
    st.stop()

citizen_uid = st.session_state.get("citizen_uid")

if not citizen_uid:
    st.error("Citizen account not found. Please log in again.")
    st.stop()

st.subheader("Submit a New Complaint")

with st.form("complaint_form"):

    citizen_name = st.text_input("Citizen Name")
    mobile = st.text_input("Mobile Number")
    pid = st.text_input("Property ID (PID)")

    category = st.selectbox(
        "Complaint Category",
        [
            "Incorrect Tax Amount",
            "Payment Problem",
            "Property Details Correction",
            "PID Related Issue",
            "Other"
        ]
    )

    subject = st.text_input("Complaint Subject")
    description = st.text_area("Describe Your Complaint")

    submit = st.form_submit_button(
        "Submit Complaint",
        use_container_width=True
    )

if submit:

    if not all([
        citizen_name.strip(),
        mobile.strip(),
        pid.strip(),
        subject.strip(),
        description.strip()
    ]):
        st.error("Please fill in all required fields.")

    elif not mobile.isdigit() or len(mobile) != 10:
        st.error("Enter a valid 10-digit mobile number.")

    else:
        complaint_id = "DHTS-" + uuid.uuid4().hex[:8].upper()

        complaint_data = {
            "complaint_id": complaint_id,
            "citizen_uid": citizen_uid,
            "citizen_name": citizen_name.strip(),
            "mobile": mobile.strip(),
            "pid": pid.strip(),
            "category": category,
            "subject": subject.strip(),
            "description": description.strip(),
            "status": "Submitted",
            "created_at": datetime.now().isoformat()
        }

        try:
            db.collection("complaints").document(
                complaint_id
            ).set(complaint_data)

            st.success("Complaint submitted successfully!")
            st.write("Your Complaint ID:", complaint_id)
            st.info("Save this ID to track your complaint.")

        except Exception as e:
            st.error("Unable to submit complaint.")
            st.caption(str(e))

st.divider()

st.subheader("Track Your Complaint")

track_id = st.text_input("Enter Complaint ID")

if st.button("Track Complaint", use_container_width=True):

    if not track_id.strip():
        st.warning("Please enter your Complaint ID.")

    else:
        try:
            complaint_ref = db.collection("complaints").document(
                track_id.strip().upper()
            )

            complaint = complaint_ref.get()

            if complaint.exists:
                data = complaint.to_dict()

                if data.get("citizen_uid") != citizen_uid:
                    st.error("Complaint not found in your account.")
                else:
                    st.success("Complaint found!")

                    st.write("Complaint ID:", data.get("complaint_id"))
                    st.write("Subject:", data.get("subject"))
                    st.write("Category:", data.get("category"))
                    st.write("Status:", data.get("status"))
                    st.write("Submitted:", data.get("created_at"))

            else:
                st.warning("No complaint found with this ID.")

        except Exception as e:
            st.error("Unable to track complaint.")
            st.caption(str(e))

# COMMON PAGE NAVIGATION
show_navigation("pages/10_Complaint_Management.py")
