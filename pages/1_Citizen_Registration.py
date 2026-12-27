from navigation import show_navigation

import streamlit as st
from firebase_admin import auth
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Citizen Registration",
    page_icon="👤",
    layout="centered"
)

apply_common_style()

st.title("👤 Citizen Registration")
st.write("Create your Digital House Tax Saathi account.")

with st.form("citizen_registration"):

    full_name = st.text_input("Full Name")
    mobile = st.text_input("Mobile Number")
    email = st.text_input("Email Address")

    password = st.text_input(
        "Create Password",
        type="password"
    )

    confirm_password = st.text_input(
        "Confirm Password",
        type="password"
    )

    submit = st.form_submit_button(
        "Register",
        use_container_width=True
    )

    if submit:

        if not all([
            full_name,
            mobile,
            email,
            password,
            confirm_password
        ]):
            st.error("Please fill in all fields.")

        elif not mobile.isdigit() or len(mobile) != 10:
            st.error("Enter a valid 10-digit mobile number.")

        elif password != confirm_password:
            st.error("Passwords do not match.")

        elif len(password) < 8:
            st.error("Password must contain at least 8 characters.")

        else:
            try:
                # Create account using Firebase Authentication
                user = auth.create_user(
                    email=email.strip(),
                    password=password,
                    display_name=full_name.strip()
                )

                # Save citizen profile in Firestore
                db.collection("citizens").document(user.uid).set({
                    "uid": user.uid,
                    "full_name": full_name.strip(),
                    "mobile": mobile,
                    "email": email.strip().lower(),
                    "role": "citizen"
                })

                st.success("Registration successful!")
                st.write("Your Citizen ID:", user.uid)

            except auth.EmailAlreadyExistsError:
                st.error("This email is already registered.")

            except Exception as e:
                st.error("Registration failed. Please check your Firebase connection.")
                st.caption(str(e))

# COMMON PAGE NAVIGATION
show_navigation("pages/1_Citizen_Registration.py")
