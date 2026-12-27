from navigation import show_navigation

import streamlit as st
from firebase_admin import auth
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Admin Property Verification",
    page_icon="🏠",
    layout="wide"
)

apply_common_style()

# ADMIN AUTHENTICATION
if not st.session_state.get("admin_logged_in", False):
    st.error("Access denied! Please login as administrator.")
    st.stop()

token = st.session_state.get("admin_id_token")

if not token:
    st.error("Admin session expired. Please login again.")
    st.stop()

try:
    decoded = auth.verify_id_token(token)
    admin_uid = decoded["uid"]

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
    st.error("Please login again.")
    st.stop()

# PAGE
st.title("🏠 Admin Property Verification")
st.write("Review property registrations submitted by citizens.")
st.divider()

try:
    records = db.collection("properties").stream()
    properties = []

    for record in records:
        data = record.to_dict()
        data["document_id"] = record.id
        properties.append(data)

except Exception:
    st.error("Unable to load property records.")
    st.stop()

# METRICS
pending = sum(
    1 for p in properties
    if p.get("status") == "Pending Verification"
)

approved = sum(
    1 for p in properties
    if p.get("status") == "Approved"
)

rejected = sum(
    1 for p in properties
    if p.get("status") == "Rejected"
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Properties", len(properties))
c2.metric("Pending", pending)
c3.metric("Approved", approved)
c4.metric("Rejected", rejected)

st.divider()
st.subheader("Property Applications")

if not properties:
    st.info("No property registrations found.")

for p in properties:
    pid = p.get("pid", "N/A")
    status = p.get("status", "Pending Verification")

    with st.expander(f"PID: {pid} | Status: {status}"):

        st.write("**Owner:**", p.get("owner_name", "N/A"))
        st.write("**Mobile:**", p.get("mobile", "N/A"))
        st.write("**Address:**", p.get("address", "N/A"))
        st.write("**City:**", p.get("city", "N/A"))
        st.write("**Property Type:**", p.get("property_type", "N/A"))
        st.write("**Area:**", p.get("area_sqft", "N/A"), "sq ft")

        options = [
            "Pending Verification",
            "Approved",
            "Rejected"
        ]

        current = (
            status if status in options
            else "Pending Verification"
        )

        new_status = st.selectbox(
            "Verification Status",
            options,
            index=options.index(current),
            key=f"property_{p['document_id']}"
        )

        if st.button(
            "Update Property Status",
            key=f"update_{p['document_id']}"
        ):
            try:
                db.collection("properties").document(
                    p["document_id"]
                ).update({
                    "status": new_status
                })

                st.success("Property status updated!")
                st.rerun()

            except Exception:
                st.error("Unable to update property status.")

st.divider()
st.caption("Digital House Tax Saathi | Property Verification")

# COMMON PAGE NAVIGATION
show_navigation("pages/14_Admin_Property_Verification.py")
