
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Digital House Tax Saathi",
    page_icon="🏠",
    layout="wide"
)

# --------------------------------------------------
# COMMON CSS
# --------------------------------------------------

css_path = Path(__file__).parent / "style.css"

if css_path.exists():
    with open(css_path, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )

st.markdown("""
<style>
.portal-title {
    text-align: center;
    color: #167D65;
    font-size: 38px;
    font-weight: bold;
}

.portal-subtitle {
    text-align: center;
    color: gray;
    font-size: 17px;
    margin-bottom: 25px;
}

.portal-card {
    background-color: #F0F8F5;
    border: 1px solid #D5E9DF;
    border-radius: 15px;
    padding: 28px;
    text-align: center;
    min-height: 230px;
}

.admin-card {
    background-color: #F0F4FA;
    border: 1px solid #D5DFEA;
}

.portal-icon {
    font-size: 55px;
}

.portal-footer {
    text-align: center;
    color: gray;
    padding: 20px;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION ROLE
# --------------------------------------------------

role = st.session_state.get("user_role")

if role == "admin" and st.session_state.get("admin_logged_in"):
    st.title("🛡️ Admin Portal")
    st.success(
        "Welcome, Administrator: "
        + st.session_state.get("admin_email", "")
    )

    st.subheader("Municipal Administration Services")

    admin_services = [
        ("📊 Admin Overview", "pages/18_Admin_Overview.py"),
        ("🏠 Admin Dashboard", "pages/7_Admin_Dashboard.py"),
        ("🏠 Property Verification", "pages/14_Admin_Property_Verification.py"),
        ("👥 Citizen Management", "pages/15_Admin_Citizen_Management.py"),
        ("👤 Citizen Profile Management", "pages/21_Admin_Citizen_Profile.py"),
        ("⚙️ Tax Configuration", "pages/22_Admin_Tax_Configuration.py"),
        ("💰 Tax Payment Management", "pages/16_Admin_Tax_Payment_Management.py"),
        ("📚 Tax Calculation History", "pages/24_Admin_Tax_Calculation_History.py"),
        ("📲 WhatsApp Management", "pages/17_Admin_WhatsApp_Management.py"),
        ("🎫 Complaint Management", "pages/13_Admin_Complaint_Management.py"),
        ("📈 Collection Reports", "pages/8_Collection_Reports.py"),
    ]

    for start in range(0, len(admin_services), 3):
        cols = st.columns(3)

        for col, service in zip(
            cols, admin_services[start:start + 3]
        ):
            title, path = service

            with col:
                if st.button(
                    title,
                    key="admin_" + path,
                    use_container_width=True
                ):
                    st.switch_page(path)

    st.divider()

    if st.button("🚪 Admin Logout", use_container_width=True):
        for key in [
            "admin_logged_in",
            "admin_uid",
            "admin_email",
            "admin_id_token",
            "user_role"
        ]:
            st.session_state.pop(key, None)

        st.rerun()


elif role == "citizen" and st.session_state.get("logged_in"):

    st.title("👤 Citizen Portal")

    st.success(
        "Welcome, Citizen: "
        + st.session_state.get("citizen_email", "")
    )

    st.subheader("Citizen Services")

    citizen_services = [
        ("📊 Citizen Dashboard", "pages/19_Citizen_Dashboard.py"),
        ("👤 My Profile", "pages/20_Citizen_Profile.py"),
        ("🏠 Property Registration", "pages/3_Property_Registration.py"),
        ("💰 House Tax Details", "pages/4_House_Tax_Details.py"),
        ("🧮 Tax Calculator", "pages/23_Citizen_Tax_Calculator.py"),
        ("💳 EasyPay", "pages/5_EasyPay.py"),
        ("📜 My Tax History", "pages/25_Citizen_Tax_History.py"),
        ("📲 WhatsApp Reminders", "pages/6_WhatsApp_Reminders.py"),
        ("🎫 Complaint Management", "pages/10_Complaint_Management.py"),
        ("🧾 Digital Receipt Locker", "pages/11_Digital_Receipt_Locker.py"),
        ("🎤 Kannada Voice Assistance", "pages/9_Kannada_Voice_Assistance.py"),
    ]

    for start in range(0, len(citizen_services), 3):
        cols = st.columns(3)

        for col, service in zip(
            cols, citizen_services[start:start + 3]
        ):
            title, path = service

            with col:
                if st.button(
                    title,
                    key="citizen_" + path,
                    use_container_width=True
                ):
                    st.switch_page(path)

    st.divider()

    if st.button("🚪 Citizen Logout", use_container_width=True):
        for key in [
            "logged_in",
            "citizen_uid",
            "citizen_email",
            "citizen_id_token",
            "user_role"
        ]:
            st.session_state.pop(key, None)

        st.rerun()


# --------------------------------------------------
# PUBLIC HOMEPAGE
# --------------------------------------------------

else:

    st.markdown(
        '<div class="portal-title">🏠 Digital House Tax Saathi</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="portal-subtitle">'
        'A Smart Digital Platform for House Tax Collection '
        'and Citizen Assistance'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("Welcome to Digital House Tax Saathi")

    st.write(
        "Please select your portal to continue."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div class="portal-card">
            <div class="portal-icon">👤</div>
            <h2>Citizen Portal</h2>
            <p>
                Register your property, view estimated tax,
                access payment guidance and manage complaints.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "🔐 Citizen Login",
            use_container_width=True
        ):
            st.switch_page("pages/2_Citizen_Login.py")

        if st.button(
            "📝 New Citizen Registration",
            use_container_width=True
        ):
            st.switch_page("pages/1_Citizen_Registration.py")

    with col2:

        st.markdown("""
        <div class="portal-card admin-card">
            <div class="portal-icon">🛡️</div>
            <h2>Admin Portal</h2>
            <p>
                Manage citizen records, verify properties,
                configure tax rates and view collection reports.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "🔐 Admin Login",
            use_container_width=True
        ):
            st.switch_page("pages/12_Admin_Login.py")

    st.divider()

    st.subheader("Our Main Features")

    feature_cols = st.columns(3)

    features = [
        "🏠 Digital Property Registration",
        "🧮 Estimated Tax Calculation",
        "💳 Guided Payment Assistance",
        "📲 WhatsApp Reminder Preparation",
        "🎫 Complaint Management",
        "📊 Municipal Administration",
        "🧾 Digital Receipt Records",
        "🎤 Kannada Voice Assistance",
        "📈 Collection Reports"
    ]

    for index, feature in enumerate(features):
        with feature_cols[index % 3]:
            st.info(feature)

    st.divider()

    st.info(
        "This is a college project prototype. "
        "Official tax calculations, payment verification "
        "and WhatsApp delivery require authorized integrations."
    )

st.markdown("""
<div class="portal-footer">
    © 2026 Digital House Tax Saathi | College Project Prototype
</div>
""", unsafe_allow_html=True)
