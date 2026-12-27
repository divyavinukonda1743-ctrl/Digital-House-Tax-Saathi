
import streamlit as st
from firebase_admin import auth
from firebase_config import db


def enforce_page_access(required_role):

    # Check login session
    if required_role == "citizen":

        logged_in = st.session_state.get("logged_in", False)
        uid = st.session_state.get("citizen_uid")
        token = st.session_state.get("citizen_id_token")
        role = st.session_state.get("user_role")

    elif required_role == "admin":

        logged_in = st.session_state.get("admin_logged_in", False)
        uid = st.session_state.get("admin_uid")
        token = st.session_state.get("admin_id_token")
        role = st.session_state.get("user_role")

    else:
        st.error("Invalid access role.")
        st.stop()

    # Reject missing or incorrect sessions
    if not logged_in or not uid or not token or role != required_role:
        st.error("Please log in using the correct portal.")

        if st.button("Go to Homepage"):
            st.switch_page("app.py")

        st.stop()

    try:

        # Verify Firebase ID token
        decoded_token = auth.verify_id_token(token)

        if decoded_token.get("uid") != uid:
            raise ValueError("User identity mismatch.")

        # Verify admin authorization again in Firestore
        if required_role == "admin":

            admin_doc = (
                db.collection("admins")
                .document(uid)
                .get()
            )

            if not admin_doc.exists:
                raise ValueError("Administrator is not authorized.")

            admin_data = admin_doc.to_dict() or {}

            if (
                admin_data.get("role") != "admin"
                or admin_data.get("active") is not True
                or admin_data.get("uid") != uid
            ):
                raise ValueError("Administrator access is disabled.")

    except Exception:

        # Clear invalid session
        keys = [
            "logged_in",
            "user_role",
            "citizen_uid",
            "citizen_email",
            "citizen_id_token",
            "admin_logged_in",
            "admin_uid",
            "admin_email",
            "admin_id_token"
        ]

        for key in keys:
            st.session_state.pop(key, None)

        st.error(
            "Your login session is invalid or expired. "
            "Please log in again."
        )

        if st.button("Return to Homepage"):
            st.switch_page("app.py")

        st.stop()
