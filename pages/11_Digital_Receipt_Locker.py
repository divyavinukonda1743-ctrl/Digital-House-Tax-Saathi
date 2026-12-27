from navigation import show_navigation

import streamlit as st
from datetime import datetime
from firebase_config import db
from common_style import apply_common_style

st.set_page_config(
    page_title="Digital Receipt Locker",
    page_icon="🧾",
    layout="centered"
)

apply_common_style()

st.title("🧾 Digital Receipt Locker")
st.write("Store and access your house tax payment receipts.")

if not st.session_state.get("logged_in", False):
    st.warning("Please log in first.")
    st.stop()

citizen_uid = st.session_state.get("citizen_uid")

if not citizen_uid:
    st.error("Citizen account not found. Please log in again.")
    st.stop()

st.subheader("Upload Payment Receipt")

with st.form("receipt_upload"):

    owner_name = st.text_input("Owner Name")
    pid = st.text_input("Property ID (PID)")

    payment_year = st.selectbox(
        "Payment Year",
        ["2025-2026", "2026-2027", "2027-2028"]
    )

    transaction_id = st.text_input("Transaction Reference Number")

    uploaded_file = st.file_uploader(
        "Upload Receipt",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    submit = st.form_submit_button(
        "Save Receipt",
        use_container_width=True
    )

if submit:

    if not all([
        owner_name.strip(),
        pid.strip(),
        transaction_id.strip(),
        uploaded_file
    ]):
        st.error("Please complete all fields and upload a receipt.")

    else:
        try:
            # Prototype storage: save receipt metadata in Firestore.
            # File bytes are not uploaded to Firebase Storage yet.
            receipt_id = (
                "DHTS-"
                + datetime.now().strftime("%Y%m%d%H%M%S")
            )

            receipt_data = {
                "receipt_id": receipt_id,
                "citizen_uid": citizen_uid,
                "owner_name": owner_name.strip(),
                "pid": pid.strip(),
                "payment_year": payment_year,
                "transaction_id": transaction_id.strip(),
                "file_name": uploaded_file.name,
                "file_type": uploaded_file.type,
                "file_size": uploaded_file.size,
                "created_at": datetime.now().isoformat()
            }

            db.collection("receipts").document(
                receipt_id
            ).set(receipt_data)

            st.session_state["uploaded_receipt_bytes"] = (
                uploaded_file.getvalue()
            )
            st.session_state["uploaded_receipt_name"] = (
                uploaded_file.name
            )

            st.success("Receipt details saved successfully!")
            st.write("Receipt ID:", receipt_id)

            st.warning(
                "Prototype limitation: Only receipt metadata is "
                "saved in Firestore. The actual file is available "
                "for download during this session only."
            )

        except Exception as e:
            st.error("Unable to save receipt details.")
            st.caption(str(e))

st.divider()

st.subheader("Download Current Session Receipt")

if "uploaded_receipt_bytes" in st.session_state:

    st.download_button(
        label="📥 Download Uploaded Receipt",
        data=st.session_state["uploaded_receipt_bytes"],
        file_name=st.session_state["uploaded_receipt_name"],
        mime="application/octet-stream",
        use_container_width=True
    )

st.divider()

st.subheader("My Saved Receipt Records")

try:
    receipt_docs = (
        db.collection("receipts")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

    receipts = [doc.to_dict() for doc in receipt_docs]

    if receipts:
        for receipt in receipts:
            with st.expander(
                f"Receipt: {receipt.get('receipt_id', '')}"
            ):
                st.write("Property ID:", receipt.get("pid"))
                st.write("Payment Year:", receipt.get("payment_year"))
                st.write("Transaction Reference:", receipt.get("transaction_id"))
                st.write("File Name:", receipt.get("file_name"))
                st.write("Uploaded:", receipt.get("created_at"))
    else:
        st.info("No receipt records found.")

except Exception as e:
    st.error("Unable to retrieve receipt records.")
    st.caption(str(e))

# COMMON PAGE NAVIGATION
show_navigation("pages/11_Digital_Receipt_Locker.py")
