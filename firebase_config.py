
import firebase_admin
from firebase_admin import credentials, firestore
import os

def connect_firebase():
    try:
        if not firebase_admin._apps:
            key_path = os.path.join(
                os.path.dirname(__file__),
                ".streamlit",
                "serviceAccountKey.json"
            )

            credential = credentials.Certificate(key_path)
            firebase_admin.initialize_app(credential)

        db = firestore.client()
        return db

    except Exception as e:
        print("Firebase connection error:", e)
        return None


db = connect_firebase()

if db:
    print("Firebase connected successfully!")
else:
    print("Firebase connection failed.")
