
import streamlit as st
import requests
from common_style import apply_common_style
from navigation import show_navigation

st.set_page_config(
    page_title="Citizen Login",
    page_icon="🔐",
    layout="centered"
)

apply_common_style()

st.title("🔐 Citizen Login")
st.write("Login to your Digital House Tax Saathi Citizen Portal.")

# Firebase API key
try:
    api_key = st.secrets["FIREBASE_API_KEY"]
except Exception:
    api_key = None

# Check whether a citizen is already logged in
if (
    st.session_state.get("logged_in", False)
    and st.session_state.get("user_role") == "citizen"
):
    st.success("You are logged in to the Citizen Portal.")
    st.write("Email:", st.session_state.get("citizen_email", ""))

    if st.button("Open Citizen Dashboard", use_container_width=True):
        st.switch_page("pages/19_Citizen_Dashboard.py")

    if st.button("Logout", use_container_width=True):
        for key in [
            "logged_in",
            "user_role",
            "citizen_uid",
            "citizen_email"
        ]:
            st.session_state.pop(key, None)

        st.rerun()

else:
    with st.form("citizen_login"):

        email = st.text_input("Email Address")

        password = st.text_input(
            "Password",
            type="password"
        )

        submit = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if submit:

            if not email or not password:
                st.error("Please enter your email and password.")

            elif not api_key:
                st.error(
                    "Firebase API key is missing. "
                    "Check your secrets.toml file."
                )

            else:
                url = (
                    "https://identitytoolkit.googleapis.com/"
                    "v1/accounts:signInWithPassword?key="
                    + api_key
                )

                try:
                    response = requests.post(
                        url,
                        json={
                            "email": email.strip(),
                            "password": password,
                            "returnSecureToken": True
                        },
                        timeout=20
                    )

                    result = response.json()

                    if response.status_code == 200:

                        # Clear any previous admin session
                        for key in [
                            "admin_logged_in",
                            "admin_uid",
                            "admin_email"
                        ]:
                            st.session_state.pop(key, None)

                        # Save citizen session
                        st.session_state["logged_in"] = True
                        st.session_state["user_role"] = "citizen"
                        st.session_state["citizen_uid"] = result["localId"]
                        st.session_state["citizen_email"] = result["email"]
                        st.session_state["citizen_id_token"] = result["idToken"]

                        st.success("Citizen login successful!")

                        st.switch_page(
                            "pages/19_Citizen_Dashboard.py"
                        )

                    else:
                        error_message = result.get(
                            "error", {}
                        ).get("message", "Login failed.")

                        if error_message in [
                            "INVALID_LOGIN_CREDENTIALS",
                            "EMAIL_NOT_FOUND",
                            "INVALID_PASSWORD"
                        ]:
                            st.error("Incorrect email or password.")
                        else:
                            st.error("Login failed: " + error_message)

                except requests.RequestException:
                    st.error(
                        "Unable to connect to Firebase. "
                        "Check your internet connection."
                    )

st.divider()

st.info(
    "This login is only for registered citizens. "
    "Administrators must use the Admin Login portal."
)

show_navigation("pages/2_Citizen_Login.py")
