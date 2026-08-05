import streamlit as st
import requests

# Backend URL
BASE_URL = "http://localhost:8088/payment"

st.set_page_config(page_title="Payment Dashboard", layout="wide")

st.title("💳 Payment Management System")
st.write("Containerized Payment Application")

menu = st.sidebar.selectbox(
    "Choose Operation",
    [
        "Service Status",
        "Add Card",
        "View All Cards",
        "Initiate Payment",
        "Verify OTP",
        "Top Up Card",
        "Transaction Status",
        "Transaction History",
        "Refund",
        "Cancel Transaction",
        "Fraud Check"
    ]
)

if menu == "Service Status":

    if st.button("Check Status"):
        try:
            response = requests.get(f"{BASE_URL}/status")

            if response.status_code == 200:
                st.success(response.text)
            else:
                st.error(response.text)

        except Exception as e:
            st.error(str(e))
