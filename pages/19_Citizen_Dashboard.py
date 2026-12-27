
import streamlit as st
from firebase_config import db
from common_style import apply_common_style
from navigation import show_navigation
from auth_guard import enforce_page_access

st.set_page_config(
    page_title="Citizen Dashboard",
    page_icon="🏠",
    layout="wide"
)

apply_common_style()

# --------------------------------------------------
# 1. CITIZEN ACCESS PROTECTION
# --------------------------------------------------

enforce_page_access("citizen")

st.title("🏠 Citizen Dashboard")
st.write("Welcome to Digital House Tax Saathi!")

citizen_uid = st.session_state.get("citizen_uid")

# --------------------------------------------------
# 2. RETRIEVE CITIZEN INFORMATION
# --------------------------------------------------

try:
    citizen_doc = (
        db.collection("citizens")
        .document(citizen_uid)
        .get()
    )

    if not citizen_doc.exists:
        st.error("Citizen account not found in Firebase.")
        st.stop()

    citizen = citizen_doc.to_dict() or {}

    properties = list(
        db.collection("properties")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

    complaints = list(
        db.collection("complaints")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

    reminders = list(
        db.collection("reminders")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

    tax_calculations = list(
        db.collection("tax_calculations")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

except Exception as e:
    st.error("Unable to load dashboard information.")
    st.caption(str(e))
    st.stop()

# --------------------------------------------------
# 3. WELCOME SECTION
# --------------------------------------------------

st.subheader(
    f"Welcome, {citizen.get('full_name', 'Citizen')}!"
)

st.caption(citizen.get("email", ""))

st.divider()

# --------------------------------------------------
# 4. DASHBOARD METRICS
# --------------------------------------------------

st.subheader("📊 Dashboard Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Registered Properties", len(properties))

with col2:
    st.metric("Total Complaints", len(complaints))

with col3:
    st.metric("Reminder Requests", len(reminders))

st.divider()

# --------------------------------------------------
# 5. TAX CALCULATION SUMMARY
# --------------------------------------------------

total_estimated_tax = sum(
    float(doc.to_dict().get("estimated_tax", 0) or 0)
    for doc in tax_calculations
)

def get_calculation_date(doc):
    return str(doc.to_dict().get("created_at", ""))

sorted_tax_calculations = sorted(
    tax_calculations,
    key=get_calculation_date
)

latest_estimate = 0

if sorted_tax_calculations:
    latest_estimate = float(
        sorted_tax_calculations[-1].to_dict().get(
            "estimated_tax", 0
        ) or 0
    )

st.subheader("🧮 My Tax Calculation Summary")

tax_col1, tax_col2, tax_col3 = st.columns(3)

with tax_col1:
    st.metric("Saved Tax Estimates", len(tax_calculations))

with tax_col2:
    st.metric(
        "Total Estimated Tax",
        f"₹{total_estimated_tax:,.2f}"
    )

with tax_col3:
    st.metric(
        "Latest Estimate",
        f"₹{latest_estimate:,.2f}"
    )

st.caption(
    "These are sample estimates, not official municipal "
    "tax demands or confirmed payments."
)

st.divider()

# --------------------------------------------------
# 6. PROPERTY INFORMATION
# --------------------------------------------------

st.subheader("🏡 My Properties")

if properties:

    for property_doc in properties:

        prop = property_doc.to_dict() or {}

        with st.expander(
            f"PID: {prop.get('pid', 'Not available')}"
        ):

            st.write("**Owner:**", prop.get("owner_name", ""))
            st.write("**Address:**", prop.get("address", ""))
            st.write("**City:**", prop.get("city", ""))
            st.write(
                "**Property Type:**",
                prop.get("property_type", "")
            )
            st.write(
                "**Verification Status:**",
                prop.get("status", "Pending")
            )

else:
    st.info("You have not registered any properties yet.")

st.divider()

# --------------------------------------------------
# 7. COMPLAINT INFORMATION
# --------------------------------------------------

st.subheader("📢 My Complaints")

if complaints:

    for complaint_doc in complaints:

        complaint = complaint_doc.to_dict() or {}

        st.write(
            f"**{complaint.get('subject', 'Complaint')}** — "
            f"{complaint.get('status', 'Submitted')}"
        )

else:
    st.info("You have not submitted any complaints.")

st.divider()

# --------------------------------------------------
# 8. WHATSAPP REMINDER INFORMATION
# --------------------------------------------------

st.subheader("📲 My WhatsApp Reminder Requests")

if reminders:

    for reminder_doc in reminders:

        reminder = reminder_doc.to_dict() or {}

        st.write(
            f"**PID:** {reminder.get('pid', 'N/A')} | "
            f"**Status:** {reminder.get('status', 'Prepared')}"
        )

else:
    st.info("No reminder requests found.")

st.divider()

# --------------------------------------------------
# 9. QUICK SERVICES
# --------------------------------------------------

st.subheader("⚡ Quick Services")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Register Property", use_container_width=True):
        st.switch_page("pages/3_Property_Registration.py")

with col2:
    if st.button("View House Tax", use_container_width=True):
        st.switch_page("pages/4_House_Tax_Details.py")

with col3:
    if st.button("Make Payment", use_container_width=True):
        st.switch_page("pages/5_EasyPay.py")

col4, col5, col6 = st.columns(3)

with col4:
    if st.button("Submit Complaint", use_container_width=True):
        st.switch_page("pages/10_Complaint_Management.py")

with col5:
    if st.button("WhatsApp Reminders", use_container_width=True):
        st.switch_page("pages/6_WhatsApp_Reminders.py")

with col6:
    if st.button("Digital Receipt Locker", use_container_width=True):
        st.switch_page("pages/11_Digital_Receipt_Locker.py")

st.divider()

# --------------------------------------------------
# 10. TAX CALCULATION SERVICES
# --------------------------------------------------

st.subheader("📚 Tax Calculation Services")

if st.button("🧮 Calculate House Tax", use_container_width=True):
    st.switch_page("pages/23_Citizen_Tax_Calculator.py")

if st.button("📜 My Tax Calculation History", use_container_width=True):
    st.switch_page("pages/25_Citizen_Tax_History.py")

st.divider()

# --------------------------------------------------
# 11. LOGOUT
# --------------------------------------------------

if st.button("🚪 Logout", use_container_width=True):

    for key in [
        "logged_in",
        "user_role",
        "citizen_uid",
        "citizen_email",
        "citizen_id_token"
    ]:
        st.session_state.pop(key, None)

    st.switch_page("app.py")

# --------------------------------------------------
# 12. NAVIGATION
# --------------------------------------------------

show_navigation("pages/19_Citizen_Dashboard.py")
