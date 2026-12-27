
import streamlit as st

st.set_page_config(
    page_title="EasyPay",
    page_icon="💳",
    layout="centered"
)

from firebase_config import db
from navigation import show_navigation
from common_style import apply_common_style
from auth_guard import enforce_page_access

apply_common_style()
enforce_page_access("citizen")

# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("💳 EasyPay – House Tax Payment")

st.write(
    "View your house tax and choose how much you want to pay."
)

if db is None:
    st.error("Firebase connection is unavailable.")
    st.stop()


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_value(data, possible_keys):
    if not isinstance(data, dict):
        return None

    for key in possible_keys:
        if key in data and data[key] not in (None, ""):
            return data[key]

    lower_data = {
        str(k).lower(): v
        for k, v in data.items()
    }

    for key in possible_keys:
        value = lower_data.get(key.lower())

        if value not in (None, ""):
            return value

    return None


def find_property(property_id):
    docs = db.collection("properties").stream()

    for doc in docs:
        data = doc.to_dict() or {}

        saved_pid = get_value(
            data,
            ["pid", "property_id", "property_pid"]
        )

        if (
            saved_pid is not None
            and str(saved_pid).strip().lower()
            == property_id.strip().lower()
        ):
            return data

    return None


def find_saved_tax(property_id):
    docs = db.collection("tax_calculations").stream()

    matching_records = []

    for doc in docs:
        data = doc.to_dict() or {}

        saved_pid = get_value(
            data,
            ["pid", "property_id", "property_pid"]
        )

        if (
            saved_pid is not None
            and str(saved_pid).strip().lower()
            == property_id.strip().lower()
        ):
            matching_records.append(data)

    if matching_records:
        return matching_records[-1]

    return None


def get_saved_amount(record):
    if not record:
        return None

    amount = get_value(
        record,
        [
            "tax_amount",
            "total_tax",
            "calculated_tax",
            "estimated_tax",
            "amount",
            "tax"
        ]
    )

    try:
        return float(amount) if amount is not None else None
    except (ValueError, TypeError):
        return None


def get_demo_rate(property_type):
    doc = db.collection(
        "tax_configuration"
    ).document("rates").get()

    if not doc.exists:
        return None

    config = doc.to_dict() or {}
    rates = config.get("rates", config)

    if not isinstance(rates, dict):
        return None

    rate = get_value(
        rates,
        [
            property_type,
            property_type.lower(),
            property_type.upper(),
            property_type.lower() + "_rate",
            property_type.lower() + "_rate_per_sqft"
        ]
    )

    try:
        return float(rate) if rate is not None else None
    except (ValueError, TypeError):
        return None


# --------------------------------------------------
# STEP 1: PROPERTY DETAILS
# --------------------------------------------------

st.subheader("Step 1: Enter Property Details")

pid = st.text_input(
    "Property ID (PID)",
    placeholder="Example: HTS2026001"
)

if st.button("Fetch Tax Amount", use_container_width=True):

    if not pid.strip():
        st.error("Please enter your Property ID.")

    else:
        try:
            property_data = find_property(pid)

            if property_data is None:
                st.session_state.pop("easypay_property", None)
                st.session_state.pop("easypay_amount", None)

                st.error(
                    "Property ID not found. Please check your PID."
                )

            else:
                saved_tax = find_saved_tax(pid)
                amount = get_saved_amount(saved_tax)

                source = "Saved tax calculation"

                if amount is None:
                    area = get_value(
                        property_data,
                        ["area_sqft", "area", "built_up_area"]
                    )

                    property_type = get_value(
                        property_data,
                        ["property_type", "type"]
                    )

                    if area is not None and property_type:
                        rate = get_demo_rate(str(property_type))

                        if rate is not None:
                            amount = float(area) * rate
                            source = (
                                "Demo estimate using configured rate"
                            )

                if amount is None or amount <= 0:
                    st.session_state.pop("easypay_property", None)
                    st.session_state.pop("easypay_amount", None)

                    st.warning(
                        "Property found, but a valid tax amount "
                        "could not be calculated. Please check "
                        "the Tax Calculator or Admin Tax Configuration."
                    )

                else:
                    st.session_state["easypay_property"] = property_data
                    st.session_state["easypay_amount"] = float(amount)
                    st.session_state["easypay_pid"] = pid.strip()
                    st.session_state["easypay_source"] = source

                    st.session_state.pop(
                        "easypay_payable_amount",
                        None
                    )

                    st.success(
                        "Property and tax amount retrieved successfully!"
                    )

        except Exception as e:
            st.error("Unable to retrieve property or tax details.")
            st.caption(str(e))


# --------------------------------------------------
# STEP 2: TAX SUMMARY
# --------------------------------------------------

if st.session_state.get("easypay_amount") is not None:

    property_data = st.session_state["easypay_property"]

    amount = float(
        st.session_state["easypay_amount"]
    )

    st.divider()

    st.subheader("Step 2: Tax Payment Summary")

    col1, col2 = st.columns(2)

    col1.metric(
        "Property ID",
        st.session_state["easypay_pid"]
    )

    col2.metric(
        "Total Tax",
        f"₹{amount:,.2f}"
    )

    st.write(
        "**Owner Name:**",
        get_value(property_data, ["owner_name", "name"])
        or "Not available"
    )

    st.write(
        "**Property Type:**",
        get_value(property_data, ["property_type"])
        or "Not available"
    )

    st.write(
        "**Property Area:**",
        get_value(property_data, ["area_sqft", "area"])
        or "Not available",
        "sq. ft."
    )

    st.caption(
        "Amount source: " + st.session_state["easypay_source"]
    )

    # --------------------------------------------------
    # STEP 3: PAYABLE AMOUNT
    # --------------------------------------------------

    st.divider()

    st.subheader("Step 3: Choose Payable Amount")

    st.write(
        "You can choose to pay the full tax amount "
        "or make a partial payment."
    )

    payable_amount = st.number_input(
        "How much amount do you want to pay? (₹)",
        min_value=1.0,
        max_value=amount,
        value=amount,
        step=100.0,
        key="easypay_payable_amount"
    )

    remaining_amount = amount - payable_amount

    col1, col2 = st.columns(2)

    col1.metric(
        "Amount to Pay",
        f"₹{payable_amount:,.2f}"
    )

    col2.metric(
        "Remaining Tax",
        f"₹{remaining_amount:,.2f}"
    )

    if remaining_amount == 0:
        st.success("You have selected full payment.")
    else:
        st.info(
            "You have selected partial payment. "
            "The remaining amount is still outstanding."
        )

    # --------------------------------------------------
    # STEP 4: PAYMENT METHOD
    # --------------------------------------------------

    st.divider()

    st.subheader("Step 4: Select Payment Method")

    payment_method = st.radio(
        "Choose your preferred payment method",
        [
            "UPI",
            "Debit / Credit Card",
            "Net Banking"
        ],
        key="easypay_method"
    )

    if payment_method == "UPI":
        st.info(
            "Open your UPI application, such as Google Pay, "
            "PhonePe or BHIM, and follow authorized municipal "
            "payment instructions."
        )

    elif payment_method == "Debit / Credit Card":
        st.info(
            "Use your card only on the official municipal "
            "payment portal."
        )

    else:
        st.info(
            "Choose your bank on the official municipal "
            "payment portal."
        )

    st.warning(
        "This college prototype does not process real payments. "
        "Never enter your UPI PIN, OTP or card details here."
    )

    # --------------------------------------------------
    # PREPARE PAYMENT
    # --------------------------------------------------

    if st.button("Prepare Payment", use_container_width=True):

        if payable_amount <= 0 or payable_amount > amount:
            st.error("Please enter a valid payable amount.")

        else:
            st.success(
                "Payment instructions prepared successfully!"
            )

            st.write(
                "**Property ID:**",
                st.session_state["easypay_pid"]
            )

            st.write(
                "**Total Tax:**",
                f"₹{amount:,.2f}"
            )

            st.write(
                "**Payable Amount:**",
                f"₹{payable_amount:,.2f}"
            )

            st.write(
                "**Remaining Tax:**",
                f"₹{remaining_amount:,.2f}"
            )

            st.write(
                "**Payment Method:**",
                payment_method
            )

            st.info(
                "This is a payment demonstration only. "
                "No real transaction has taken place and "
                "the outstanding tax has not been updated."
            )


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

show_navigation("pages/5_EasyPay.py")
