import streamlit as st
import requests

BASE_URL = "http://payment-service:8088/payment"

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

# ----------------------------
# SERVICE STATUS
# ----------------------------
if menu == "Service Status":

    st.header("Service Status")

    if st.button("Check Status"):
        try:
            response = requests.get(f"{BASE_URL}/status")

            if response.status_code == 200:
                st.success(response.text)
            else:
                st.error(response.text)

        except Exception as e:
            st.error(str(e))

# ----------------------------
# ADD CARD
# ----------------------------
elif menu == "Add Card":

    st.header("Add New Card")

    cardNumber = st.text_input("Card Number")
    cardType = st.selectbox("Card Type", ["VISA", "MASTERCARD"])
    cvv = st.text_input("CVV")
    balance = st.number_input("Balance", min_value=0.0)

    if st.button("Add Card"):

        payload = {
            "cardNumber": cardNumber,
            "cardType": cardType,
            "cvv": cvv,
            "balance": balance
        }

        try:
            response = requests.post(
                f"{BASE_URL}/addcard",
                json=payload
            )

            st.write(response.json())

        except Exception as e:
            st.error(str(e))

# ----------------------------
# VIEW ALL CARDS
# ----------------------------
elif menu == "View All Cards":

    st.header("All Cards")

    if st.button("Load Cards"):

        try:
            response = requests.get(
                f"{BASE_URL}/allcards"
            )

            st.json(response.json())

        except Exception as e:
            st.error(str(e))

# ----------------------------
# INITIATE PAYMENT
# ----------------------------
elif menu == "Initiate Payment":

    st.header("Initiate Payment")

    cardNumber = st.text_input("Card Number")
    cardType = st.selectbox("Card Type", ["VISA", "MASTERCARD"])
    cvv = st.text_input("CVV")
    amount = st.number_input("Amount", min_value=1.0)

    if st.button("Pay"):

        payload = {
            "cardNumber": cardNumber,
            "cardType": cardType,
            "cvv": cvv,
            "amount": amount
        }

        try:
            response = requests.post(
                f"{BASE_URL}/initiate",
                json=payload
            )

            st.json(response.json())

        except Exception as e:
            st.error(str(e))


# ----------------------------
# VERIFY OTP
# ----------------------------
elif menu == "Verify OTP":

    st.header("Verify OTP")

    transactionId = st.text_input("Transaction ID")
    otp = st.text_input("OTP")

    if st.button("Verify"):

        payload = {
            "transactionId": transactionId,
            "otp": otp
        }

        try:
            response = requests.post(
                f"{BASE_URL}/verify",
                json=payload
            )

            st.json(response.json())

        except Exception as e:
            st.error(str(e))


# ----------------------------
# TOP UP CARD
# ----------------------------
elif menu == "Top Up Card":

    st.header("Top Up Card")

    cardNumber = st.text_input("Card Number")
    amount = st.number_input("Top Up Amount", min_value=1.0)
    updatedBy = st.text_input("Updated By")

    if st.button("Top Up"):

        payload = {
            "cardNumber": cardNumber,
            "amount": amount,
            "updatedBy": updatedBy
        }

        try:
            response = requests.put(
                f"{BASE_URL}/topupcard",
                json=payload
            )

            st.json(response.json())

        except Exception as e:
            st.error(str(e))


# ----------------------------
# TRANSACTION STATUS
# ----------------------------
elif menu == "Transaction Status":

    st.header("Transaction Status")

    transactionId = st.text_input("Transaction ID")

    if st.button("Get Status"):

        try:
            response = requests.get(
                f"{BASE_URL}/status/{transactionId}"
            )

            st.write(response.text)

        except Exception as e:
            st.error(str(e))

# ----------------------------
# TRANSACTION HISTORY
# ----------------------------
elif menu == "Transaction History":

    st.header("Transaction History")

    cardNumber = st.text_input("Card Number")

    if st.button("Get History"):

        try:
            response = requests.get(
                f"{BASE_URL}/history/{cardNumber}"
            )

            st.json(response.json())

        except Exception as e:
            st.error(str(e))


# ----------------------------
# REFUND
# ----------------------------
elif menu == "Refund":

    st.header("Refund")

    transactionId = st.text_input("Transaction ID")

    if st.button("Refund"):

        try:
            response = requests.post(
                f"{BASE_URL}/refund",
                json=transactionId
            )

            st.json(response.json())

        except Exception as e:
            st.error(str(e))


# ----------------------------
# CANCEL TRANSACTION
# ----------------------------
elif menu == "Cancel Transaction":

    st.header("Cancel Transaction")

    transactionId = st.text_input("Transaction ID")

    if st.button("Cancel"):

        try:
            response = requests.post(
                f"{BASE_URL}/cancel/{transactionId}"
            )

            st.write(response.text)

        except Exception as e:
            st.error(str(e))


# ----------------------------
# FRAUD CHECK
# ----------------------------
elif menu == "Fraud Check":

    st.header("Fraud Check")

    transactionId = st.text_input("Transaction ID")

    if st.button("Check Fraud"):

        try:
            response = requests.get(
                f"{BASE_URL}/fraud-check/{transactionId}"
            )

            st.write(response.text)

        except Exception as e:
            st.error(str(e))

