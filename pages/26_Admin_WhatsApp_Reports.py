
import streamlit as st
import pandas as pd
from firebase_admin import auth
from firebase_config import db
from common_style import apply_common_style
from navigation import show_navigation

st.set_page_config(
    page_title="Admin WhatsApp Reports",
    page_icon="📊",
    layout="wide"
)

apply_common_style()

# --------------------------------------------------
# ADMIN AUTHENTICATION
# --------------------------------------------------

if not st.session_state.get("admin_logged_in", False):
    st.error("Access denied. Please login as administrator.")
    st.stop()

token = st.session_state.get("admin_id_token")

if not token:
    st.error("Admin session expired. Please login again.")
    st.stop()

try:
    decoded = auth.verify_id_token(token)
    admin_uid = decoded["uid"]

    if admin_uid != st.session_state.get("admin_uid"):
        raise ValueError("Admin identity mismatch")

    admin_doc = db.collection("admins").document(admin_uid).get()

    if not admin_doc.exists:
        raise ValueError("Unauthorized administrator")

    admin_data = admin_doc.to_dict() or {}

    if (
        admin_data.get("role") != "admin"
        or admin_data.get("active") is not True
        or admin_data.get("uid") != admin_uid
    ):
        raise ValueError("Admin access disabled")

except Exception:
    st.session_state["admin_logged_in"] = False
    st.session_state["user_role"] = None
    st.session_state.pop("admin_uid", None)
    st.session_state.pop("admin_email", None)
    st.session_state.pop("admin_id_token", None)

    st.error("Please login again.")
    st.stop()

# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("📊 Admin WhatsApp Reminder Reports")

st.write(
    "Monitor house-tax WhatsApp reminder activity "
    "and review citizen reminder records."
)

st.warning(
    "Sent status represents administrator confirmation "
    "after manually sending the message through WhatsApp. "
    "It is not an automatic delivery receipt."
)

st.divider()

# --------------------------------------------------
# FETCH REMINDERS
# --------------------------------------------------

try:
    docs = db.collection("reminders").stream()

    reminders = []

    for doc in docs:
        data = doc.to_dict() or {}
        data["document_id"] = doc.id
        reminders.append(data)

except Exception as e:
    st.error("Unable to retrieve reminder reports.")
    st.caption(str(e))
    st.stop()

# --------------------------------------------------
# CALCULATE STATISTICS
# --------------------------------------------------

total = len(reminders)

sent = sum(
    1 for r in reminders
    if r.get("status") == "Sent"
)

prepared = sum(
    1 for r in reminders
    if r.get("status") == "Prepared"
)

approved = sum(
    1 for r in reminders
    if r.get("status") == "Approved"
)

failed = sum(
    1 for r in reminders
    if r.get("status") == "Failed"
)

cancelled = sum(
    1 for r in reminders
    if r.get("status") == "Cancelled"
)

awaiting = prepared + approved

# --------------------------------------------------
# METRIC CARDS
# --------------------------------------------------

st.subheader("📈 Reminder Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Total Reminders", total)
c2.metric("Admin Confirmed Sent", sent)
c3.metric("Awaiting Sending", awaiting)

c4, c5, c6 = st.columns(3)

c4.metric("Prepared", prepared)
c5.metric("Failed", failed)
c6.metric("Cancelled", cancelled)

st.divider()

# --------------------------------------------------
# STATUS CHART
# --------------------------------------------------

st.subheader("📊 Reminder Status Analysis")

status_data = pd.DataFrame({
    "Status": [
        "Sent",
        "Prepared",
        "Approved",
        "Failed",
        "Cancelled"
    ],
    "Count": [
        sent,
        prepared,
        approved,
        failed,
        cancelled
    ]
})

if total > 0:
    st.bar_chart(
        status_data.set_index("Status"),
        use_container_width=True
    )
else:
    st.info("No reminder data available for the chart.")

st.divider()

# --------------------------------------------------
# SEARCH AND FILTER
# --------------------------------------------------

st.subheader("🔍 Search Reminder Records")

search = st.text_input(
    "Search by citizen name, mobile number or PID"
).strip().lower()

status_filter = st.selectbox(
    "Filter by Reminder Status",
    [
        "All",
        "Sent",
        "Prepared",
        "Approved",
        "Failed",
        "Cancelled"
    ]
)

filtered = []

for r in reminders:

    searchable = " ".join([
        str(r.get("citizen_name", "")),
        str(r.get("mobile", "")),
        str(r.get("pid", ""))
    ]).lower()

    matches_search = search in searchable

    matches_status = (
        status_filter == "All"
        or r.get("status", "Prepared") == status_filter
    )

    if matches_search and matches_status:
        filtered.append(r)

# --------------------------------------------------
# DISPLAY TABLE
# --------------------------------------------------

st.subheader("📋 Detailed Reminder Records")

if filtered:

    rows = []

    for r in filtered:

        rows.append({
            "Citizen": r.get("citizen_name", "N/A"),
            "Mobile": r.get("mobile", "N/A"),
            "PID": r.get("pid", "N/A"),
            "Pending Amount": r.get("pending_amount", 0),
            "Due Date": r.get("due_date", "N/A"),
            "Reminder Type": r.get("reminder_type", "N/A"),
            "Status": r.get("status", "N/A"),
            "Created At": r.get("created_at", "N/A")
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "📥 Download Filtered Reminder Report",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="whatsapp_reminder_report.csv",
        mime="text/csv"
    )

else:
    st.info("No matching reminder records found.")

st.divider()

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "Digital House Tax Saathi | Admin WhatsApp Reports"
)

show_navigation("pages/26_Admin_WhatsApp_Reports.py")
