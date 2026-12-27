
import streamlit as st

CITIZEN_PAGES = [
    ("Citizen Dashboard", "pages/19_Citizen_Dashboard.py"),
    ("Citizen Profile", "pages/20_Citizen_Profile.py"),
    ("Property Registration", "pages/3_Property_Registration.py"),
    ("House Tax Details", "pages/4_House_Tax_Details.py"),
    ("EasyPay", "pages/5_EasyPay.py"),
    ("WhatsApp Reminders", "pages/6_WhatsApp_Reminders.py"),
    ("Complaint Management", "pages/10_Complaint_Management.py"),
    ("Digital Receipt Locker", "pages/11_Digital_Receipt_Locker.py"),
    ("Kannada Voice Assistance", "pages/9_Kannada_Voice_Assistance.py"),
    ("Citizen Tax Calculator", "pages/23_Citizen_Tax_Calculator.py"),
    ("Citizen Tax History", "pages/25_Citizen_Tax_History.py"),
]

ADMIN_PAGES = [
    ("Admin Overview", "pages/18_Admin_Overview.py"),
    ("Admin Dashboard", "pages/7_Admin_Dashboard.py"),
    ("Property Verification", "pages/14_Admin_Property_Verification.py"),
    ("Citizen Management", "pages/15_Admin_Citizen_Management.py"),
    ("Citizen Profile Management", "pages/21_Admin_Citizen_Profile.py"),
    ("Tax Configuration", "pages/22_Admin_Tax_Configuration.py"),
    ("Tax Payment Management", "pages/16_Admin_Tax_Payment_Management.py"),
    ("Tax Calculation History", "pages/24_Admin_Tax_Calculation_History.py"),
    ("WhatsApp Management", "pages/17_Admin_WhatsApp_Management.py"),
    ("Complaint Management", "pages/13_Admin_Complaint_Management.py"),
    ("Collection Reports", "pages/8_Collection_Reports.py"),
    ("WhatsApp Reports", "pages/26_Admin_WhatsApp_Reports.py"),
]

def show_navigation(current_page):

    role = st.session_state.get("user_role")

    if role == "admin" and st.session_state.get("admin_logged_in"):
        pages = ADMIN_PAGES

    elif role == "citizen" and st.session_state.get("logged_in"):
        pages = CITIZEN_PAGES

    else:
        pages = []

    st.divider()
    st.markdown("### 🧭 Page Navigation")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("🏠 Home", use_container_width=True):
            st.switch_page("app.py")

    current_index = next(
        (
            i for i, (_, path) in enumerate(pages)
            if path == current_page
        ),
        None
    )

    with col2:
        if current_index is not None and current_index > 0:
            if st.button("⬅️ Previous", use_container_width=True):
                st.switch_page(pages[current_index - 1][1])
        else:
            st.button(
                "⬅️ Previous",
                disabled=True,
                use_container_width=True
            )

    with col3:
        if current_index is not None and current_index < len(pages) - 1:
            if st.button("Next ➡️", use_container_width=True):
                st.switch_page(pages[current_index + 1][1])
        else:
            st.button(
                "Next ➡️",
                disabled=True,
                use_container_width=True
            )

    st.divider()
