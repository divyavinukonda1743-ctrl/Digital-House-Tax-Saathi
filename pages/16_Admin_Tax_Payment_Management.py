from navigation import show_navigation

import streamlit as st
import pandas as pd
from firebase_admin import auth
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Admin Tax Payment Management",
    page_icon="💰",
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
st.title("💰 Admin Tax Payment Management")
st.write("Monitor house-tax payment demonstration records.")
st.warning(
    "Demo module: These records are not verified bank or UPI transactions."
)
st.divider()

# FETCH PAYMENT RECORDS
try:
    records = db.collection("payments").stream()
    payments = []

    for record in records:
        data = record.to_dict()
        data["document_id"] = record.id
        payments.append(data)

except Exception:
    st.error("Unable to retrieve payment records.")
    st.stop()

# METRICS
total_records = len(payments)

successful = [
    p for p in payments
    if str(p.get("status", "")).lower() == "success"
]

total_collection = sum(
    float(p.get("amount", 0) or 0)
    for p in successful
)

c1, c2, c3 = st.columns(3)
c1.metric("Total Payment Records", total_records)
c2.metric("Successful Demo Payments", len(successful))
c3.metric("Demo Collection", f"₹{total_collection:,.2f}")

st.divider()

# SEARCH
st.subheader("🔍 Search Payment Records")

search_pid = st.text_input("Enter Property ID (PID)").strip().lower()

filtered = [
    p for p in payments
    if search_pid in str(p.get("pid", "")).lower()
]

# TABLE
st.subheader("📋 Payment Records")

if filtered:
    rows = []

    for p in filtered:
        rows.append({
            "Payment ID": p.get("payment_id", p["document_id"]),
            "PID": p.get("pid", "N/A"),
            "Citizen ID": p.get("citizen_uid", "N/A"),
            "Amount": p.get("amount", 0),
            "Method": p.get("method", "N/A"),
            "Status": p.get("status", "N/A")
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Payment Records CSV",
        data=csv,
        file_name="tax_payment_records.csv",
        mime="text/csv"
    )

else:
    st.info("No matching payment records found.")

st.divider()
st.caption("Digital House Tax Saathi | Payment Administration")

# COMMON PAGE NAVIGATION
show_navigation("pages/16_Admin_Tax_Payment_Management.py")
