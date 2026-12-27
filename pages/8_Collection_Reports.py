
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Collection Reports",
    page_icon="📈",
    layout="wide"
)

from common_style import apply_common_style
from navigation import show_navigation
from auth_guard import enforce_page_access

# --------------------------------------------------
# PAGE SECURITY
# --------------------------------------------------

apply_common_style()
enforce_page_access("admin")

# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("📈 House Tax Collection Reports")

st.write(
    "View monthly house-tax collection and pending-tax reports."
)

st.warning(
    "The figures below are fictional demonstration data. "
    "They are not actual municipal collection records."
)

st.divider()

# --------------------------------------------------
# DEMONSTRATION DATA
# --------------------------------------------------

data = {
    "Month": [
        "April", "May", "June", "July",
        "August", "September", "October", "November"
    ],
    "Collection (₹)": [
        150000, 180000, 200000, 170000,
        220000, 250000, 190000, 280000
    ],
    "Pending Tax (₹)": [
        50000, 45000, 40000, 42000,
        35000, 30000, 32000, 25000
    ]
}

df = pd.DataFrame(data)

# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

total_collection = df["Collection (₹)"].sum()
total_pending = df["Pending Tax (₹)"].sum()
average_collection = df["Collection (₹)"].mean()

st.subheader("📊 Collection Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Collection",
    f"₹{total_collection:,.0f}"
)

col2.metric(
    "Total Pending Tax",
    f"₹{total_pending:,.0f}"
)

col3.metric(
    "Average Monthly Collection",
    f"₹{average_collection:,.0f}"
)

st.divider()

# --------------------------------------------------
# COLLECTION CHART
# --------------------------------------------------

st.subheader("📈 Monthly Tax Collection")

st.bar_chart(
    df.set_index("Month")[["Collection (₹)"]]
)

# --------------------------------------------------
# PENDING TAX CHART
# --------------------------------------------------

st.subheader("📉 Monthly Pending Tax")

st.line_chart(
    df.set_index("Month")[["Pending Tax (₹)"]]
)

st.divider()

# --------------------------------------------------
# DETAILED REPORT
# --------------------------------------------------

st.subheader("📋 Detailed Collection Report")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# CSV DOWNLOAD
# --------------------------------------------------

csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Collection Report (CSV)",
    data=csv_data,
    file_name="house_tax_collection_report.csv",
    mime="text/csv",
    use_container_width=True
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "Digital House Tax Saathi | Collection Reports"
)

show_navigation("pages/8_Collection_Reports.py")
