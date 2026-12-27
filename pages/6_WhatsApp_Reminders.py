
import streamlit as st
import pandas as pd
from firebase_config import db
from navigation import show_navigation
from common_style import apply_common_style
from auth_guard import enforce_page_access

st.set_page_config(
    page_title="My WhatsApp Reminders",
    page_icon="📲",
    layout="wide"
)

apply_common_style()
enforce_page_access("citizen")

# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("📲 My WhatsApp Tax Reminders")

st.write(
    "View house-tax reminders sent by your municipal administrator."
)

if db is None:
    st.error("Firebase connection is unavailable.")
    st.stop()

citizen_uid = st.session_state.get("citizen_uid")

if not citizen_uid:
    st.error("Citizen account not found. Please login again.")
    st.stop()

st.info(
    "This page is for viewing your reminders only. "
    "Only the administrator can create and send WhatsApp reminders."
)

st.divider()

# --------------------------------------------------
# FETCH ONLY LOGGED-IN CITIZEN'S REMINDERS
# --------------------------------------------------

try:
    docs = (
        db.collection("reminders")
        .where("citizen_uid", "==", citizen_uid)
        .stream()
    )

    reminders = []

    for doc in docs:
        data = doc.to_dict() or {}
        data["document_id"] = doc.id
        reminders.append(data)

except Exception as e:
    st.error("Unable to retrieve your reminders.")
    st.caption(str(e))
    st.stop()

# --------------------------------------------------
# SORT REMINDERS
# --------------------------------------------------

reminders.sort(
    key=lambda r: str(r.get("created_at", "")),
    reverse=True
)

# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

total = len(reminders)

sent = sum(
    1 for r in reminders
    if r.get("status") == "Sent"
)

prepared = sum(
    1 for r in reminders
    if r.get("status") in ["Prepared", "Approved"]
)

c1, c2, c3 = st.columns(3)

c1.metric("Total Reminders", total)
c2.metric("Admin Confirmed Sent", sent)
c3.metric("Awaiting Sending", prepared)

st.divider()

# --------------------------------------------------
# DISPLAY REMINDER HISTORY
# --------------------------------------------------

st.subheader("📋 My Reminder History")

if not reminders:

    st.info(
        "You have no WhatsApp reminders yet. "
        "Your administrator will send a reminder when required."
    )

else:

    for reminder in reminders:

        citizen_name = reminder.get(
            "citizen_name",
            "House Tax Reminder"
        )

        pid = reminder.get("pid", "N/A")
        status = reminder.get("status", "Prepared")

        with st.expander(
            f"📲 {citizen_name} | PID: {pid} | {status}",
            expanded=False
        ):

            st.write(
                "**Property ID:**",
                pid
            )

            st.write(
                "**Registered Mobile:**",
                reminder.get("mobile", "Not available")
            )

            st.write(
                "**Pending Tax Amount:** ₹",
                f"{float(reminder.get('pending_amount', 0) or 0):,.2f}"
            )

            st.write(
                "**Payment Due Date:**",
                reminder.get("due_date", "Not available")
            )

            st.write(
                "**Reminder Type:**",
                reminder.get("reminder_type", "Not available")
            )

            st.write(
                "**Reminder Created:**",
                str(reminder.get("created_at", "Not available"))[:10]
            )

            st.divider()

            st.subheader("💬 Reminder Message")

            message = reminder.get("message", "")

            if message:
                st.text_area(
                    "WhatsApp Message",
                    value=message,
                    height=180,
                    disabled=True,
                    key=f"citizen_message_{reminder['document_id']}"
                )
            else:
                st.info("No message preview is available.")

            st.divider()

            if status == "Sent":
                st.success(
                    "The administrator has confirmed that this reminder "
                    "was sent through WhatsApp."
                )

            elif status in ["Prepared", "Approved"]:
                st.warning(
                    "Your reminder is prepared and is awaiting "
                    "manual sending by the administrator."
                )

            elif status == "Failed":
                st.error(
                    "The administrator has marked this reminder as failed."
                )

            elif status == "Cancelled":
                st.info("This reminder has been cancelled.")

            else:
                st.info(f"Reminder status: {status}")

st.divider()

# --------------------------------------------------
# DOWNLOAD OWN REMINDER HISTORY
# --------------------------------------------------

if reminders:

    rows = []

    for r in reminders:
        rows.append({
            "Property ID": r.get("pid", "N/A"),
            "Pending Amount": r.get("pending_amount", 0),
            "Due Date": r.get("due_date", "N/A"),
            "Reminder Type": r.get("reminder_type", "N/A"),
            "Status": r.get("status", "N/A"),
            "Created At": r.get("created_at", "N/A")
        })

    df = pd.DataFrame(rows)

    st.download_button(
        "📥 Download My Reminder History",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="my_whatsapp_reminders.csv",
        mime="text/csv"
    )

# --------------------------------------------------
# FOOTER AND NAVIGATION
# --------------------------------------------------

st.caption(
    "Digital House Tax Saathi | Citizen WhatsApp Reminder Portal"
)

show_navigation("pages/6_WhatsApp_Reminders.py")
