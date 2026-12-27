
import streamlit as st
import pandas as pd
from datetime import datetime
from urllib.parse import quote
from firebase_admin import auth
from firebase_config import db
from common_style import apply_common_style
from navigation import show_navigation

st.set_page_config(
    page_title="Admin WhatsApp Management",
    page_icon="📲",
    layout="wide"
)

apply_common_style()

# --------------------------------------------------
# ADMIN AUTHENTICATION
# --------------------------------------------------

if not st.session_state.get("admin_logged_in", False):
    st.error("Please login as administrator.")
    st.stop()

token = st.session_state.get("admin_id_token")

if not token:
    st.error("Admin session expired. Please login again.")
    st.stop()

try:
    decoded = auth.verify_id_token(token)
    admin_uid = decoded["uid"]

    if admin_uid != st.session_state.get("admin_uid"):
        raise ValueError("Admin identity mismatch")

    admin_doc = db.collection("admins").document(admin_uid).get()

    if not admin_doc.exists:
        raise ValueError("Admin not authorized")

    admin_data = admin_doc.to_dict() or {}

    if (
        admin_data.get("role") != "admin"
        or admin_data.get("active") is not True
        or admin_data.get("uid") != admin_uid
    ):
        raise ValueError("Admin access disabled")

except Exception:
    st.session_state["admin_logged_in"] = False
    st.session_state["user_role"] = None
    st.session_state.pop("admin_uid", None)
    st.session_state.pop("admin_email", None)
    st.session_state.pop("admin_id_token", None)

    st.error("Admin session invalid. Please login again.")
    st.stop()

# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("📲 Admin WhatsApp Reminder Management")

st.write(
    "Prepare personalized house-tax reminders "
    "and send them manually through WhatsApp."
)

st.warning(
    "Manual WhatsApp integration: The system prepares the message "
    "and opens WhatsApp. The administrator must press Send in WhatsApp. "
    "Delivery is not verified automatically."
)

st.divider()

# --------------------------------------------------
# FETCH CITIZENS AND PROPERTIES
# --------------------------------------------------

try:
    citizen_docs = db.collection("citizens").stream()
    property_docs = db.collection("properties").stream()
    reminder_docs = db.collection("reminders").stream()

    citizens = []

    for doc in citizen_docs:
        data = doc.to_dict() or {}
        data["document_id"] = doc.id
        citizens.append(data)

    properties = []

    for doc in property_docs:
        data = doc.to_dict() or {}
        data["document_id"] = doc.id
        properties.append(data)

    reminders = []

    for doc in reminder_docs:
        data = doc.to_dict() or {}
        data["document_id"] = doc.id
        reminders.append(data)

except Exception:
    st.error("Unable to retrieve Firestore records.")
    st.stop()

# --------------------------------------------------
# METRICS
# --------------------------------------------------

total = len(reminders)

prepared = sum(
    1 for r in reminders
    if r.get("status") == "Prepared"
)

sent = sum(
    1 for r in reminders
    if r.get("status") == "Sent"
)

failed = sum(
    1 for r in reminders
    if r.get("status") == "Failed"
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Reminders", total)
c2.metric("Prepared", prepared)
c3.metric("Admin Confirmed Sent", sent)
c4.metric("Failed", failed)

st.divider()

# --------------------------------------------------
# CREATE NEW REMINDER
# --------------------------------------------------

st.header("➕ Create New Citizen Reminder")

if not citizens:
    st.info("No registered citizens are available.")

else:
    citizen_options = {}

    for citizen in citizens:
        uid = citizen.get("uid") or citizen["document_id"]

        name = citizen.get("full_name", "Citizen")
        mobile = citizen.get("mobile", "Not available")

        citizen_options[
            f"{name} | {mobile} | {uid}"
        ] = uid

    selected_citizen_label = st.selectbox(
        "Select Citizen",
        list(citizen_options.keys())
    )

    selected_uid = citizen_options[selected_citizen_label]

    selected_citizen = next(
        (
            c for c in citizens
            if (c.get("uid") or c["document_id"]) == selected_uid
        ),
        {}
    )

    citizen_properties = [
        p for p in properties
        if p.get("citizen_uid") == selected_uid
    ]

    if not citizen_properties:
        st.warning(
            "No property registered under this citizen's account."
        )

    else:
        property_options = {}

        for prop in citizen_properties:
            pid = str(prop.get("pid", ""))
            property_options[
                f"PID: {pid} | {prop.get('owner_name', 'Owner')}"
            ] = prop

        selected_property_label = st.selectbox(
            "Select Property",
            list(property_options.keys())
        )

        selected_property = property_options[
            selected_property_label
        ]

        mobile = str(
            selected_property.get("mobile")
            or selected_citizen.get("mobile")
            or ""
        ).strip()

        st.write("**Citizen:**", selected_citizen.get("full_name", "N/A"))
        st.write("**Mobile:**", mobile)
        st.write("**PID:**", selected_property.get("pid", "N/A"))

        consent = st.checkbox(
            "I confirm that this citizen has agreed to receive "
            "WhatsApp tax reminders."
        )

        pending_amount = st.number_input(
            "Pending House Tax Amount (₹)",
            min_value=0.0,
            step=100.0
        )

        due_date = st.date_input(
            "Tax Payment Due Date"
        )

        reminder_type = st.selectbox(
            "Reminder Type",
            [
                "Payment Due Reminder",
                "Payment Overdue Reminder",
                "General Tax Reminder"
            ]
        )

        if st.button(
            "Generate WhatsApp Reminder",
            use_container_width=True
        ):

            if not mobile.isdigit() or len(mobile) != 10:
                st.error(
                    "The citizen must have a valid 10-digit mobile number."
                )

            elif not consent:
                st.error(
                    "Please confirm citizen consent before preparing a reminder."
                )

            elif pending_amount <= 0:
                st.error("Enter a pending amount greater than zero.")

            else:
                citizen_name = selected_citizen.get(
                    "full_name",
                    selected_property.get("owner_name", "Citizen")
                )

                pid = str(selected_property.get("pid", ""))

                message = (
                    f"Dear {citizen_name},\n\n"
                    f"This is a house-tax reminder from "
                    f"Digital House Tax Saathi.\n\n"
                    f"Property ID: {pid}\n"
                    f"Pending Amount: Rs. {pending_amount:,.2f}\n"
                    f"Due Date: {due_date.strftime('%d-%m-%Y')}\n"
                    f"Reminder Type: {reminder_type}\n\n"
                    f"Please contact your municipal office for "
                    f"payment assistance.\n\n"
                    f"Thank you."
                )

                reminder_data = {
                    "citizen_uid": selected_uid,
                    "citizen_name": citizen_name,
                    "mobile": mobile,
                    "pid": pid,
                    "pending_amount": pending_amount,
                    "due_date": due_date.strftime("%d-%m-%Y"),
                    "reminder_type": reminder_type,
                    "consent": True,
                    "message": message,
                    "status": "Prepared",
                    "created_by_admin_uid": admin_uid,
                    "created_at": datetime.now().isoformat(),
                    "send_method": "Manual WhatsApp"
                }

                try:
                    doc_ref = db.collection("reminders").add(
                        reminder_data
                    )

                    st.session_state["last_reminder_id"] = doc_ref[1].id

                    st.success("WhatsApp reminder prepared successfully!")
                    st.rerun()

                except Exception as e:
                    st.error("Unable to save reminder.")
                    st.caption(str(e))

st.divider()

# --------------------------------------------------
# SEND PREPARED REMINDERS
# --------------------------------------------------

st.header("📤 Send WhatsApp Reminders")

for reminder in reminders:

    if reminder.get("status") not in ["Prepared", "Approved"]:
        continue

    document_id = reminder["document_id"]

    with st.expander(
        f"{reminder.get('citizen_name', 'Citizen')} | "
        f"PID: {reminder.get('pid', 'N/A')} | "
        f"Status: {reminder.get('status', 'Prepared')}"
    ):

        st.write("**Mobile:**", reminder.get("mobile", "N/A"))
        st.write("**Pending Amount:** ₹", reminder.get("pending_amount", 0))
        st.write("**Due Date:**", reminder.get("due_date", "N/A"))
        st.write("**Consent:**", reminder.get("consent", False))

        message = reminder.get("message", "")

        st.text_area(
            "WhatsApp Message",
            value=message,
            height=180,
            key=f"message_{document_id}"
        )

        mobile = str(reminder.get("mobile", "")).strip()

        if reminder.get("consent") is not True:
            st.error("Consent is not confirmed. Do not send this reminder.")

        elif not mobile.isdigit() or len(mobile) != 10:
            st.error("Invalid mobile number. Correct the citizen record first.")

        else:
            whatsapp_url = (
                f"https://wa.me/91{mobile}?text={quote(message)}"
            )

            st.link_button(
                "📲 Open WhatsApp and Review Message",
                whatsapp_url,
                use_container_width=True
            )

            st.caption(
                "WhatsApp opens with the message filled in. "
                "Review it and press Send manually."
            )

            confirm_sent = st.checkbox(
                "I have manually pressed Send in WhatsApp.",
                key=f"confirm_{document_id}"
            )

            if st.button(
                "Confirm Message Sent",
                key=f"sent_{document_id}",
                disabled=not confirm_sent
            ):

                try:
                    db.collection("reminders").document(
                        document_id
                    ).update({
                        "status": "Sent",
                        "sent_confirmed_at": datetime.now().isoformat(),
                        "sent_confirmed_by": admin_uid
                    })

                    st.success(
                        "Reminder marked as admin-confirmed sent."
                    )
                    st.rerun()

                except Exception as e:
                    st.error("Unable to update reminder status.")
                    st.caption(str(e))

st.divider()

# --------------------------------------------------
# REMINDER HISTORY
# --------------------------------------------------

st.header("📋 Reminder History")

if reminders:

    rows = []

    for r in reminders:
        rows.append({
            "Citizen": r.get("citizen_name", "N/A"),
            "Mobile": r.get("mobile", "N/A"),
            "PID": r.get("pid", "N/A"),
            "Amount": r.get("pending_amount", 0),
            "Due Date": r.get("due_date", "N/A"),
            "Type": r.get("reminder_type", "N/A"),
            "Status": r.get("status", "N/A")
        })

    df = pd.DataFrame(rows)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Reminder Records CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="reminder_records.csv",
        mime="text/csv"
    )

else:
    st.info("No reminder records available.")

st.divider()

st.caption(
    "Digital House Tax Saathi | Manual WhatsApp Reminder System"
)

show_navigation("pages/17_Admin_WhatsApp_Management.py")
