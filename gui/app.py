import streamlit as st
import requests

API_URL = "http://payment-service:8088/payment"

st.set_page_config(
    page_title="Payment Management System",
    page_icon="💳",
    layout="wide"
)

# Header
st.title("💳 Payment Management System")
st.subheader("📊 Dashboard")


# Dashboard cards
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Cards", "10")

with col2:
    st.metric("Total Balance", "₹50,000")

with col3:
    st.metric("Transactions", "25")
import streamlit as st
import requests

API_URL = "http://payment-service:8088/payment"

st.set_page_config(
    page_title="Payment Management System",
    page_icon="💳",
    layout="wide"
)

# Header
st.title("💳 Payment Management System")
st.subheader("📊 Dashboard")


# Dashboard cards
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Cards", "10")

with col2:
    st.metric("Total Balance", "₹50,000")

with col3:
    st.metric("Transactions", "25")

with col4:
    st.metric("Fraud Checks", "0")


st.divider()


# Sidebar
menu = st.sidebar.radio(
    "Choose Operation",
    [
        "🏠 Dashboard",
        "💰 Initiate Payment",
        "🔍 Service Status",
        "📜 Transaction History",
        "🛡 Fraud Check"
    ]
)


# Dashboard
if menu == "🏠 Dashboard":

    st.success("Payment System is Running ✅")

    st.write(
        """
        Welcome to Payment Management System.

        Features:
        - Card Management
        - Secure Payments
        - Transaction Monitoring
        - Fraud Detection
        """
    )


# Service Status
elif menu == "🔍 Service Status":

    if st.button("Check API"):

        try:
            r = requests.get(API_URL + "/status")

            st.success("Service Status: Running ✅")
            st.code(r.text)

        except Exception as e:
            st.error(e)



# Payment
elif menu == "💰 Initiate Payment":

    st.subheader("Make Payment")

    card_number = st.text_input("Card Number")

    cvv = st.text_input(
        "CVV",
        type="password"
    )

    amount = st.number_input(
        "Amount",
        min_value=1.0
    )


    card_type = st.selectbox(
        "Card Type",
        [
            "VISA",
            "MASTER",
            "RUPAY"
        ]
    )


    if st.button("💳 Pay Now"):

        payload = {
            "cardNumber": card_number,
            "cvv": cvv,
            "amount": amount,
            "cardType": card_type
        }


        try:

            response = requests.post(
                API_URL + "/initiate",
                json=payload
            )


            if response.status_code == 200:
                st.success("Payment Successful ✅")
            else:
                st.error("Payment Failed ❌")


            st.json(response.json())


        except Exception as e:
            st.error(e)



elif menu == "📜 Transaction History":

    st.info("Transaction history module coming soon")



elif menu == "🛡 Fraud Check":

    st.info("Fraud detection module coming soon")
with col4:
    st.metric("Fraud Checks", "0")


st.divider()


# Sidebar
menu = st.sidebar.radio(
    "Choose Operation",
    [
        "🏠 Dashboard",
        "💰 Initiate Payment",
        "🔍 Service Status",
        "📜 Transaction History",
        "🛡 Fraud Check"
    ]
)


# Dashboard
if menu == "🏠 Dashboard":

    st.success("Payment System is Running ✅")

    st.write(
        """
        Welcome to Payment Management System.

        Features:
        - Card Management
        - Secure Payments
        - Transaction Monitoring
        - Fraud Detection
        """
    )


# Service Status
elif menu == "🔍 Service Status":

    if st.button("Check API"):

        try:
            r = requests.get(API_URL + "/status")

            st.success("Service Status: Running ✅")
            st.code(r.text)

        except Exception as e:
            st.error(e)



# Payment
elif menu == "💰 Initiate Payment":

    st.subheader("Make Payment")

    card_number = st.text_input("Card Number")

    cvv = st.text_input(
        "CVV",
        type="password"
    )

    amount = st.number_input(
        "Amount",
        min_value=1.0
    )


    card_type = st.selectbox(
        "Card Type",
        [
            "VISA",
            "MASTER",
            "RUPAY"
        ]
    )


    if st.button("💳 Pay Now"):

        payload = {
            "cardNumber": card_number,
            "cvv": cvv,
            "amount": amount,
            "cardType": card_type
        }


        try:

            response = requests.post(
                API_URL + "/initiate",
                json=payload
            )


            if response.status_code == 200:
                st.success("Payment Successful ✅")
            else:
                st.error("Payment Failed ❌")


            st.json(response.json())


        except Exception as e:
            st.error(e)



elif menu == "📜 Transaction History":

    st.info("Transaction history module coming soon")



elif menu == "🛡 Fraud Check":

    st.info("Fraud detection module coming soon")
