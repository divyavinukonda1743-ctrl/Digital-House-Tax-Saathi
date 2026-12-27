from navigation import show_navigation

import streamlit as st
from firebase_config import db
from firebase_admin import auth
from datetime import datetime
from common_style import apply_common_style

st.set_page_config(
    page_title="Admin Tax Configuration",
    page_icon="💰",
    layout="centered"
)

apply_common_style()

st.title("💰 Admin Tax Configuration")
st.write("Configure demonstration property tax rates.")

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
        raise ValueError("Admin access denied.")

except Exception:
    st.error("Admin verification failed. Please log in again.")
    st.session_state["admin_logged_in"] = False
    st.stop()

# Sample default rates (per square foot, per year)
default_rates = {
    "Residential": 2.0,
    "Commercial": 5.0,
    "Industrial": 4.0
}

# Read saved rates
try:
    config_ref = db.collection("tax_configuration").document("rates")
    config_doc = config_ref.get()

    if config_doc.exists:
        saved_rates = config_doc.to_dict()
        rates = {
            "Residential": float(saved_rates.get("Residential", 2.0)),
            "Commercial": float(saved_rates.get("Commercial", 5.0)),
            "Industrial": float(saved_rates.get("Industrial", 4.0))
        }
    else:
        rates = default_rates.copy()

except Exception as e:
    st.error("Unable to load tax configuration.")
    st.caption(str(e))
    st.stop()

st.subheader("Property Tax Rates")

st.info(
    "These are sample annual rates per square foot for demonstration only."
)

with st.form("tax_configuration_form"):

    residential = st.number_input(
        "Residential rate (₹ per sq. ft.)",
        min_value=0.0,
        value=rates["Residential"],
        step=0.5
    )

    commercial = st.number_input(
        "Commercial rate (₹ per sq. ft.)",
        min_value=0.0,
        value=rates["Commercial"],
        step=0.5
    )

    industrial = st.number_input(
        "Industrial rate (₹ per sq. ft.)",
        min_value=0.0,
        value=rates["Industrial"],
        step=0.5
    )

    save = st.form_submit_button(
        "Save Tax Rates",
        use_container_width=True
    )

if save:
    try:
        config_ref.set({
            "Residential": residential,
            "Commercial": commercial,
            "Industrial": industrial,
            "updated_by": admin_uid,
            "updated_at": datetime.now().isoformat()
        })

        st.success("Demo tax rates saved successfully!")
        st.rerun()

    except Exception as e:
        st.error("Unable to save tax rates.")
        st.caption(str(e))

st.divider()

st.subheader("Estimated Tax Calculator")

property_type = st.selectbox(
    "Select Property Type",
    ["Residential", "Commercial", "Industrial"]
)

area = st.number_input(
    "Property Area (square feet)",
    min_value=1,
    value=1200,
    step=100
)

current_rates = {
    "Residential": residential if "residential" in locals() else rates["Residential"],
    "Commercial": commercial if "commercial" in locals() else rates["Commercial"],
    "Industrial": industrial if "industrial" in locals() else rates["Industrial"]
}

estimated_tax = area * current_rates[property_type]

st.metric("Estimated Annual Property Tax", f"₹{estimated_tax:,.2f}")

st.caption(
    "Calculation: Property area × sample rate. "
    "This estimate is not an official municipal tax demand."
)

# COMMON PAGE NAVIGATION
show_navigation("pages/22_Admin_Tax_Configuration.py")
