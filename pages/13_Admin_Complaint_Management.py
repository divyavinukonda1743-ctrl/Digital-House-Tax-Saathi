from navigation import show_navigation

import streamlit as st
from firebase_admin import auth
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Admin Complaint Management",
    page_icon="📢",
    layout="wide"
)

apply_common_style()

# ADMIN AUTHENTICATION
if not st.session_state.get("admin_logged_in", False):
    st.error("Access denied! Please login as administrator.")
    st.stop()

admin_token = st.session_state.get("admin_id_token")

if not admin_token:
    st.error("Admin session expired. Please login again.")
    st.stop()

try:
    decoded_token = auth.verify_id_token(admin_token)
    admin_uid = decoded_token["uid"]

    admin_doc = db.collection("admins").document(admin_uid).get()

    if not admin_doc.exists:
        st.error("Unauthorized administrator.")
        st.stop()

    admin_data = admin_doc.to_dict()

    if (
        admin_data.get("role") != "admin"
        or admin_data.get("active") is not True
        or admin_data.get("uid") != admin_uid
    ):
        st.error("Administrator access is not authorized.")
        st.stop()

except Exception:
    st.session_state["admin_logged_in"] = False
    st.session_state.pop("admin_uid", None)
    st.session_state.pop("admin_email", None)
    st.session_state.pop("admin_id_token", None)
    st.error("Admin verification failed. Please login again.")
    st.stop()


# PAGE TITLE
st.title("📢 Admin Complaint Management")
st.write("View and manage complaints submitted by citizens.")
st.divider()

# FETCH COMPLAINTS
try:
    complaints = db.collection("complaints").stream()

    complaint_list = []

    for complaint in complaints:
        data = complaint.to_dict()
        data["document_id"] = complaint.id
        complaint_list.append(data)

except Exception as e:
    st.error("Unable to retrieve complaints.")
    st.caption(str(e))
    st.stop()


# METRICS
total = len(complaint_list)

pending = sum(
    1 for c in complaint_list
    if c.get("status", "Submitted") in ["Submitted", "Pending"]
)

resolved = sum(
    1 for c in complaint_list
    if c.get("status") == "Resolved"
)

col1, col2, col3 = st.columns(3)

col1.metric("Total Complaints", total)
col2.metric("Pending Complaints", pending)
col3.metric("Resolved Complaints", resolved)

st.divider()

# SEARCH
st.subheader("🔍 Search Complaints")

search_id = st.text_input("Enter Complaint ID")

filtered = complaint_list

if search_id.strip():
    filtered = [
        c for c in complaint_list
        if search_id.strip().lower()
        in str(c.get("complaint_id", "")).lower()
    ]

# DISPLAY COMPLAINTS
st.subheader("📋 Citizen Complaints")

if not filtered:
    st.info("No complaints found.")
else:
    for complaint in filtered:
        complaint_id = complaint.get(
            "complaint_id",
            complaint["document_id"]
        )

        status = complaint.get("status", "Submitted")

        with st.expander(
            f"Complaint: {complaint_id} | Status: {status}"
        ):
            st.write("**Citizen Name:**", complaint.get("name", "N/A"))
            st.write("**Mobile:**", complaint.get("mobile", "N/A"))
            st.write("**Property ID:**", complaint.get("pid", "N/A"))
            st.write("**Category:**", complaint.get("category", "N/A"))
            st.write("**Subject:**", complaint.get("subject", "N/A"))
            st.write("**Description:**")
            st.write(complaint.get("description", "N/A"))

            status_options = [
                "Submitted",
                "Pending",
                "In Progress",
                "Resolved",
                "Rejected"
            ]

            current_status = (
                status if status in status_options
                else "Submitted"
            )

            new_status = st.selectbox(
                "Update Complaint Status",
                status_options,
                index=status_options.index(current_status),
                key=f"status_{complaint['document_id']}"
            )

            if st.button(
                "Update Status",
                key=f"update_{complaint['document_id']}"
            ):
                try:
                    db.collection("complaints").document(
                        complaint["document_id"]
                    ).update({
                        "status": new_status
                    })

                    st.success("Complaint status updated!")
                    st.rerun()

                except Exception as e:
                    st.error("Unable to update complaint status.")
                    st.caption(str(e))

st.divider()
st.caption("Digital House Tax Saathi | Municipal Administration")

# COMMON PAGE NAVIGATION
show_navigation("pages/13_Admin_Complaint_Management.py")
