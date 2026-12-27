
import firebase_admin
from firebase_admin import credentials, firestore
import os
import streamlit as st


def connect_firebase():
    try:
        if not firebase_admin._apps:

            # Online hosting: read credentials from Streamlit Secrets
            try:
                service_account_info = dict(
                    st.secrets["firebase_service_account"]
                )
            except Exception:
                service_account_info = None

            if service_account_info:
                credential = credentials.Certificate(
                    service_account_info
                )
            else:
                # Local development: use the local JSON file
                key_path = os.path.join(
                    os.path.dirname(__file__),
                    ".streamlit",
                    "serviceAccountKey.json"
                )

                credential = credentials.Certificate(key_path)

            firebase_admin.initialize_app(credential)

        return firestore.client()

    except Exception as e:
        print("Firebase connection error:", e)
        return None


db = connect_firebase()
