from navigation import show_navigation

import streamlit as st
from firebase_config import db
from firebase_admin import auth
from common_style import apply_common_style

st.set_page_config(
    page_title="Admin Overview",
    page_icon="📊",
    layout="wide"
)

apply_common_style()

# --------------------------------------------------
# 1. PAGE TITLE
# --------------------------------------------------

st.title("📊 Municipal Admin Overview")
st.write("Digital House Tax Saathi - Administration Dashboard")

# --------------------------------------------------
# 2. ADMIN LOGIN CHECK
# --------------------------------------------------

if not st.session_state.get("admin_logged_in", False):
    st.warning("Please log in as an administrator.")
    st.switch_page("pages/12_Admin_Login.py")
    st.stop()

admin_uid = st.session_state.get("admin_uid")
admin_id_token = st.session_state.get("admin_id_token")

if not admin_uid or not admin_id_token:
    st.error("Admin session information is missing.")
    st.session_state["admin_logged_in"] = False
    st.stop()

# --------------------------------------------------
# 3. VERIFY ADMIN AUTHENTICATION
# --------------------------------------------------

try:
    decoded_token = auth.verify_id_token(admin_id_token)

    if decoded_token.get("uid") != admin_uid:
        raise ValueError("Admin UID verification failed.")

    admin_doc = (
        db.collection("admins")
        .document(admin_uid)
        .get()
    )

    if not admin_doc.exists:
        raise ValueError("Admin account not found.")

    admin_data = admin_doc.to_dict()

    if (
        admin_data.get("role") != "admin"
        or admin_data.get("active") is not True
        or admin_data.get("uid") != admin_uid
    ):
        raise ValueError("Admin permission denied.")

except Exception as e:
    st.session_state["admin_logged_in"] = False
    st.session_state["admin_uid"] = None
    st.session_state["admin_email"] = None
    st.session_state["admin_id_token"] = None

    st.error("Admin verification failed. Please log in again.")
    st.caption(str(e))
    st.stop()

# --------------------------------------------------
# 4. ADMIN WELCOME
# --------------------------------------------------

st.success("Administrator authentication successful.")

st.subheader(
    f"Welcome, {admin_data.get('name', 'Administrator')}!"
)

st.caption(
    st.session_state.get("admin_email", "")
)

st.divider()

# --------------------------------------------------
# 5. RETRIEVE FIRESTORE DATA
# --------------------------------------------------

try:
    citizens = list(
        db.collection("citizens").stream()
    )

    properties = list(
        db.collection("properties").stream()
    )

    complaints = list(
        db.collection("complaints").stream()
    )

    payments = list(
        db.collection("payments").stream()
    )

    tax_calculations = list(
        db.collection("tax_calculations").stream()
    )

except Exception as e:
    st.error("Unable to retrieve dashboard information.")
    st.caption(str(e))
    st.stop()

# --------------------------------------------------
# 6. CALCULATE DASHBOARD COUNTS
# --------------------------------------------------

total_citizens = len(citizens)
total_properties = len(properties)

pending_properties = sum(
    1 for doc in properties
    if doc.to_dict().get("status") == "Pending Verification"
)

approved_properties = sum(
    1 for doc in properties
    if doc.to_dict().get("status") == "Approved"
)

total_complaints = len(complaints)

unresolved_complaints = sum(
    1 for doc in complaints
    if doc.to_dict().get("status")
    not in ["Resolved", "Rejected"]
)

total_payments = len(payments)

# --------------------------------------------------
# 7. MAIN DASHBOARD METRICS
# --------------------------------------------------

st.subheader("📈 Overall Dashboard Statistics")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Registered Citizens", total_citizens)

with col2:
    st.metric("Total Properties", total_properties)

with col3:
    st.metric("Pending Property Verification", pending_properties)

col4, col5, col6 = st.columns(3)

with col4:
    st.metric("Approved Properties", approved_properties)

with col5:
    st.metric("Total Complaints", total_complaints)

with col6:
    st.metric("Unresolved Complaints", unresolved_complaints)

st.metric("Payment Records", total_payments)

st.divider()

# --------------------------------------------------
# 8. TAX CALCULATION OVERVIEW
# --------------------------------------------------

st.subheader("🧮 Tax Calculation Overview")

total_tax_estimates = len(tax_calculations)

total_estimated_amount = sum(
    float(
        doc.to_dict().get("estimated_tax", 0) or 0
    )
    for doc in tax_calculations
)

tax_col1, tax_col2 = st.columns(2)

with tax_col1:
    st.metric(
        "Total Saved Tax Estimates",
        total_tax_estimates
    )

with tax_col2:
    st.metric(
        "Total Estimated Tax Amount",
        f"₹{total_estimated_amount:,.2f}"
    )

st.caption(
    "These figures represent saved sample tax estimates. "
    "They are not actual municipal collections or confirmed payments."
)

st.divider()

# --------------------------------------------------
# 9. ADMIN QUICK ACCESS
# --------------------------------------------------

st.subheader("⚡ Admin Quick Access")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🏠 Property Verification", use_container_width=True):
        st.switch_page("pages/14_Admin_Property_Verification.py")

with col2:
    if st.button("👥 Citizen Management", use_container_width=True):
        st.switch_page("pages/15_Admin_Citizen_Management.py")

with col3:
    if st.button("💳 Tax Payment Management", use_container_width=True):
        st.switch_page("pages/16_Admin_Tax_Payment_Management.py")

col4, col5, col6 = st.columns(3)

with col4:
    if st.button("📲 WhatsApp Management", use_container_width=True):
        st.switch_page("pages/17_Admin_WhatsApp_Management.py")

with col5:
    if st.button("📢 Complaint Management", use_container_width=True):
        st.switch_page("pages/13_Admin_Complaint_Management.py")

with col6:
    if st.button("📊 Collection Reports", use_container_width=True):
        st.switch_page("pages/8_Collection_Reports.py")

st.divider()

# --------------------------------------------------
# 10. TAX MANAGEMENT
# --------------------------------------------------

st.subheader("🧮 Tax Management")

tax_btn1, tax_btn2 = st.columns(2)

with tax_btn1:
    if st.button("⚙️ Manage Tax Rates", use_container_width=True):
        st.switch_page("pages/22_Admin_Tax_Configuration.py")

with tax_btn2:
    if st.button("📚 View Tax Calculation History", use_container_width=True):
        st.switch_page("pages/24_Admin_Tax_Calculation_History.py")

st.divider()

# --------------------------------------------------
# 11. ADMIN LOGOUT
# --------------------------------------------------

if st.button("🚪 Admin Logout"):

    st.session_state["admin_logged_in"] = False
    st.session_state["admin_uid"] = None
    st.session_state["admin_email"] = None
    st.session_state["admin_id_token"] = None

    st.success("Admin logged out successfully.")
    st.switch_page("pages/12_Admin_Login.py")

# COMMON PAGE NAVIGATION
show_navigation("pages/18_Admin_Overview.py")
