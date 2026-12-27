from navigation import show_navigation

import streamlit as st
import pandas as pd
from firebase_admin import auth
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Admin Citizen Management",
    page_icon="👥",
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
st.title("👥 Admin Citizen Management")
st.write("View and search registered citizen accounts.")
st.divider()

# FETCH CITIZENS
try:
    records = db.collection("citizens").stream()

    citizens = []

    for record in records:
        data = record.to_dict()
        data["document_id"] = record.id
        citizens.append(data)

except Exception:
    st.error("Unable to retrieve citizen records.")
    st.stop()

# METRICS
st.metric("Total Registered Citizens", len(citizens))

# SEARCH
st.subheader("🔍 Search Citizens")

search = st.text_input(
    "Search using name, email or mobile number"
).strip().lower()

filtered = []

for citizen in citizens:
    searchable = " ".join([
        str(citizen.get("full_name", "")),
        str(citizen.get("email", "")),
        str(citizen.get("mobile", ""))
    ]).lower()

    if search in searchable:
        filtered.append(citizen)

# TABLE
st.subheader("📋 Registered Citizens")

if filtered:
    display_data = []

    for citizen in filtered:
        display_data.append({
            "Citizen ID": citizen.get("uid", citizen["document_id"]),
            "Full Name": citizen.get("full_name", "N/A"),
            "Mobile": citizen.get("mobile", "N/A"),
            "Email": citizen.get("email", "N/A"),
            "Role": citizen.get("role", "citizen")
        })

    df = pd.DataFrame(display_data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Citizen Records CSV",
        data=csv,
        file_name="citizen_records.csv",
        mime="text/csv"
    )

else:
    st.info("No citizen records found.")

st.divider()
st.caption("Digital House Tax Saathi | Citizen Administration")

# COMMON PAGE NAVIGATION
show_navigation("pages/15_Admin_Citizen_Management.py")
