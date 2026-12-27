
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Admin Dashboard",
    page_icon="📊",
    layout="wide"
)

apply_common_style()

from firebase_config import db
from firebase_admin import auth
from navigation import show_navigation
from common_style import apply_common_style


# --------------------------------------------------
# ADMIN LOGIN VERIFICATION
# --------------------------------------------------

if not st.session_state.get("admin_logged_in", False):
    st.error("Access denied! Please login as an administrator.")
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
        st.error("Unauthorized administrator account.")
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


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("📊 Municipal Admin Dashboard")

st.write(
    "Monitor property registrations and house tax collection."
)

st.caption(
    "Prototype dashboard using records stored in Firebase."
)

st.divider()


# --------------------------------------------------
# FETCH PROPERTY RECORDS
# --------------------------------------------------

try:
    property_docs = db.collection("properties").stream()

    properties = []

    for doc in property_docs:
        data = doc.to_dict()
        data["document_id"] = doc.id
        properties.append(data)

except Exception as e:
    st.error("Unable to retrieve property records.")
    st.caption(str(e))
    st.stop()


# --------------------------------------------------
# PROPERTY STATISTICS
# --------------------------------------------------

total_properties = len(properties)

pending_verification = sum(
    1 for p in properties
    if p.get("status") == "Pending Verification"
)

verified_properties = sum(
    1 for p in properties
    if p.get("status") == "Verified"
)

st.subheader("🏠 Property Registration Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Properties",
    total_properties
)

col2.metric(
    "Pending Verification",
    pending_verification
)

col3.metric(
    "Verified Properties",
    verified_properties
)

st.divider()


# --------------------------------------------------
# REGISTERED PROPERTIES
# --------------------------------------------------

st.subheader("📋 Registered Properties")

if properties:

    df = pd.DataFrame([
        {
            "Owner Name": p.get("owner_name", ""),
            "Mobile": p.get("mobile", ""),
            "PID": p.get("pid", ""),
            "City": p.get("city", ""),
            "Property Type": p.get("property_type", ""),
            "Area (sq. ft.)": p.get("area_sqft", 0),
            "Status": p.get("status", "Unknown")
        }
        for p in properties
    ])

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------
    # SEARCH PROPERTY
    # --------------------------------------------------

    st.subheader("🔍 Search Property")

    search_pid = st.text_input(
        "Enter Property ID",
        key="admin_dashboard_search_pid"
    )

    if search_pid:

        result = df[
            df["PID"].astype(str).str.contains(
                search_pid,
                case=False,
                na=False
            )
        ]

        if not result.empty:
            st.success("Matching property found.")
            st.dataframe(
                result,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning("No matching property found.")

    # --------------------------------------------------
    # PROPERTY REGISTRATION CHART
    # --------------------------------------------------

    st.subheader("📈 Property Registration Chart")

    chart_data = pd.DataFrame({
        "Category": [
            "Pending Verification",
            "Verified"
        ],
        "Count": [
            pending_verification,
            verified_properties
        ]
    })

    st.bar_chart(
        chart_data.set_index("Category")
    )

else:
    st.info("No property registrations found yet.")


# --------------------------------------------------
# TAX COLLECTION INFORMATION
# --------------------------------------------------

st.divider()

st.subheader("💰 Tax Collection Information")

st.info(
    "Tax collection figures are not connected to official "
    "municipal payment records yet. They will be added after "
    "authorized payment data integration."
)

col1, col2 = st.columns(2)

col1.metric(
    "Verified Tax Collection",
    "Not available"
)

col2.metric(
    "Outstanding Tax",
    "Not available"
)


# --------------------------------------------------
# COMMON PAGE NAVIGATION
# --------------------------------------------------

show_navigation("pages/7_Admin_Dashboard.py")
