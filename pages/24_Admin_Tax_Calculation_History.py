from navigation import show_navigation

import streamlit as st
import pandas as pd
from firebase_config import db
from firebase_admin import auth
from common_style import apply_common_style

st.set_page_config(
    page_title="Admin Tax Calculation History",
    page_icon="📊",
    layout="wide"
)

apply_common_style()

st.title("📊 Admin Tax Calculation History")
st.write("View tax estimates saved by registered citizens.")

# Admin login verification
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
        raise ValueError("Admin access denied.")

except Exception:
    st.error("Admin verification failed. Please log in again.")
    st.session_state["admin_logged_in"] = False
    st.stop()

# Retrieve calculations
try:
    calculation_docs = list(
        db.collection("tax_calculations").stream()
    )

except Exception as e:
    st.error("Unable to load tax calculation records.")
    st.caption(str(e))
    st.stop()

records = []

for doc in calculation_docs:
    data = doc.to_dict()

    records.append({
        "Calculation ID": data.get("calculation_id", doc.id),
        "Citizen UID": data.get("citizen_uid", ""),
        "Property ID": data.get("pid", ""),
        "Property Type": data.get("property_type", ""),
        "Area (sq. ft.)": data.get("area_sqft", 0),
        "Rate (₹)": data.get("rate_per_sqft", 0),
        "Estimated Tax (₹)": data.get("estimated_tax", 0),
        "Date": data.get("created_at", ""),
        "Status": data.get("status", "Estimated - Not Paid")
    })

st.divider()

# Dashboard metrics
total_records = len(records)
total_estimated = sum(
    float(r["Estimated Tax (₹)"]) for r in records
)

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Calculations", total_records)

with col2:
    st.metric("Total Estimated Tax", f"₹{total_estimated:,.2f}")

st.divider()

# Search
st.subheader("Citizen Tax Calculation Records")

search = st.text_input(
    "Search by Property ID or Citizen UID"
)

filtered_records = [
    r for r in records
    if search.lower() in (
        str(r["Property ID"]) + str(r["Citizen UID"])
    ).lower()
]

if filtered_records:
    df = pd.DataFrame(filtered_records)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Calculation Report (CSV)",
        data=csv,
        file_name="tax_calculation_history.csv",
        mime="text/csv"
    )

else:
    st.info("No matching tax calculation records found.")

st.caption(
    "These are demonstration tax estimates, not official tax demands "
    "or verified payments."
)

# COMMON PAGE NAVIGATION
show_navigation("pages/24_Admin_Tax_Calculation_History.py")
