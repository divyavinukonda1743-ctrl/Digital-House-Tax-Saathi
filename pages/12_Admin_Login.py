
import streamlit as st
import requests
from firebase_config import db
from common_style import apply_common_style
from navigation import show_navigation

st.set_page_config(
    page_title="Admin Login",
    page_icon="🛡️",
    layout="centered"
)

apply_common_style()

st.title("🛡️ Municipal Administrator Login")
st.write("Authorized administrators only.")

try:
    api_key = st.secrets["FIREBASE_API_KEY"]
except Exception:
    api_key = None


# --------------------------------------------------
# ALREADY LOGGED-IN ADMIN
# --------------------------------------------------

if (
    st.session_state.get("admin_logged_in", False)
    and st.session_state.get("user_role") == "admin"
):
    st.success("Administrator is logged in.")

    st.write(
        "Admin email:",
        st.session_state.get("admin_email", "")
    )

    if st.button("Open Admin Overview", use_container_width=True):
        st.switch_page("pages/18_Admin_Overview.py")

    if st.button("Admin Logout", use_container_width=True):

        for key in [
            "admin_logged_in",
            "admin_uid",
            "admin_email",
            "admin_id_token",
            "user_role",
            "logged_in",
            "citizen_uid",
            "citizen_email",
            "citizen_id_token"
        ]:
            st.session_state.pop(key, None)

        st.rerun()

    st.stop()


# --------------------------------------------------
# ADMIN LOGIN FORM
# --------------------------------------------------

with st.form("admin_login_form"):

    email = st.text_input("Admin Email")

    password = st.text_input(
        "Admin Password",
        type="password"
    )

    submit = st.form_submit_button(
        "Admin Login",
        use_container_width=True
    )


if submit:

    if not email or not password:
        st.error("Enter your email and password.")

    elif not api_key:
        st.error("Firebase API key is missing.")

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

                uid = result.get("localId")

                # Verify administrator in Firestore
                admin_doc = (
                    db.collection("admins")
                    .document(uid)
                    .get()
                )

                if admin_doc.exists:

                    admin_data = admin_doc.to_dict() or {}

                    if (
                        admin_data.get("role") == "admin"
                        and admin_data.get("active") is True
                        and admin_data.get("uid") == uid
                    ):

                        # Clear citizen session
                        for key in [
                            "logged_in",
                            "citizen_uid",
                            "citizen_email",
                            "citizen_id_token"
                        ]:
                            st.session_state.pop(key, None)

                        # Save admin session
                        st.session_state["admin_logged_in"] = True
                        st.session_state["admin_uid"] = uid
                        st.session_state["admin_email"] = result["email"]
                        st.session_state["admin_id_token"] = result["idToken"]
                        st.session_state["user_role"] = "admin"

                        st.success("Admin login successful!")

                        st.switch_page(
                            "pages/18_Admin_Overview.py"
                        )

                    else:
                        st.error(
                            "This account is not an active administrator."
                        )

                else:
                    st.error("Admin account is not authorized.")

            else:

                error_message = result.get(
                    "error", {}
                ).get("message", "Login failed.")

                st.error(
                    "Admin login failed: " + error_message
                )

        except requests.RequestException:
            st.error("Unable to connect to Firebase.")

        except Exception as e:
            st.error(
                "Admin verification failed. Check Firebase configuration."
            )
            st.error(str(e))


st.divider()

st.info(
    "This portal is restricted to authorized municipal administrators."
)

show_navigation("pages/12_Admin_Login.py")
