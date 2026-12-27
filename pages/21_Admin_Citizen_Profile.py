from navigation import show_navigation

import streamlit as st
import pandas as pd
from firebase_admin import auth
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Admin Citizen Profiles",
    page_icon="👥",
    layout="wide"
)

apply_common_style()

st.title("👥 Admin Citizen Profile Management")
st.write("View individual citizen account and property information.")

# Admin authentication
if not st.session_state.get("admin_logged_in", False):
    st.warning("Please log in using your Admin account.")
    st.stop()

admin_uid = st.session_state.get("admin_uid")
id_token = st.session_state.get("admin_id_token")

try:
    decoded_token = auth.verify_id_token(id_token)

    if decoded_token.get("uid") != admin_uid:
        raise ValueError("Admin identity mismatch.")

    admin_doc = db.collection("admins").document(admin_uid).get()

    if not admin_doc.exists:
        raise ValueError("Admin account not found.")

    admin_data = admin_doc.to_dict()

    if (
        admin_data.get("role") != "admin"
        or admin_data.get("active") is not True
        or admin_data.get("uid") != admin_uid
    ):
        raise ValueError("Admin access is not authorized.")

except Exception:
    st.error("Admin verification failed. Please log in again.")
    st.session_state["admin_logged_in"] = False
    st.stop()

# Retrieve citizens
try:
    citizen_docs = list(db.collection("citizens").stream())
    property_docs = list(db.collection("properties").stream())

except Exception as e:
    st.error("Unable to retrieve citizen records.")
    st.caption(str(e))
    st.stop()

citizens = []

for doc in citizen_docs:
    data = doc.to_dict()
    data["citizen_uid"] = doc.id
    citizens.append(data)

st.metric("Total Registered Citizens", len(citizens))

if not citizens:
    st.info("No citizen records are available.")
    st.stop()

# Search citizens
search = st.text_input(
    "Search by citizen name, email or mobile number"
)

filtered = [
    c for c in citizens
    if search.lower() in (
        str(c.get("full_name", "")) +
        str(c.get("email", "")) +
        str(c.get("mobile", ""))
    ).lower()
]

st.subheader("Citizen Records")

table_data = []

for citizen in filtered:
    table_data.append({
        "Name": citizen.get("full_name", ""),
        "Email": citizen.get("email", ""),
        "Mobile": citizen.get("mobile", ""),
        "Citizen ID": citizen.get("citizen_uid", "")
    })

if table_data:
    st.dataframe(
        pd.DataFrame(table_data),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No matching citizens found.")

st.divider()

# Individual citizen profile
st.subheader("View Individual Citizen Profile")

options = {
    f"{c.get('full_name', 'Citizen')} - {c.get('mobile', '')}": c
    for c in filtered
}

if options:
    selected_name = st.selectbox(
        "Select a citizen",
        list(options.keys())
    )

    selected = options[selected_name]
    selected_uid = selected["citizen_uid"]

    st.markdown("### Personal Details")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Full Name:**", selected.get("full_name", ""))
        st.write("**Email:**", selected.get("email", ""))

    with col2:
        st.write("**Mobile:**", selected.get("mobile", ""))
        st.write("**Citizen ID:**", selected_uid)

    st.markdown("### Registered Properties")

    citizen_properties = [
        p.to_dict()
        for p in property_docs
        if p.to_dict().get("citizen_uid") == selected_uid
    ]

    if citizen_properties:
        st.dataframe(
            pd.DataFrame(citizen_properties),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("This citizen has not registered any properties.")

st.caption(
    "Demonstration page. Use fictional records until production "
    "security and municipal authorization are implemented."
)

# COMMON PAGE NAVIGATION
show_navigation("pages/21_Admin_Citizen_Profile.py")
