import streamlit as st
import requests
import pandas as pd


# ----------------------------
# CONFIGURATION
# ----------------------------

BASE_URL = "http://payment-service:8088/payment"


st.set_page_config(
    page_title="PaySecure",
    page_icon="💳",
    layout="wide"
)


# ----------------------------
# CUSTOM STYLE
# ----------------------------

st.markdown(
"""
<style>

.stApp{
    background:#f5f7fb;
}

[data-testid="stSidebar"]{
    background:#111827;
}

</style>
""",
unsafe_allow_html=True
)



# ----------------------------
# SIDEBAR
# ----------------------------


st.sidebar.title("💳 PaySecure")

st.sidebar.write(
"""
Payment Management System

DevOps Internship Project
"""
)


menu = st.sidebar.selectbox(
    "Choose Operation",
    [
        "🏠 Dashboard",
        "Service Status",
        "Add Card",
        "View All Cards",
        "Initiate Payment",
        "Verify OTP",
        "Top Up Card",
        "Transaction History",
        "Refund",
        "Cancel Transaction",
        "Fraud Check"
    ]
)



# ==================================================
# DASHBOARD
# ==================================================

if menu == "🏠 Dashboard":


    st.header("💳 PaySecure Dashboard")


    st.markdown(
    """
    <div style="
    background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);
    padding:30px;
    border-radius:20px;
    color:white;
    ">

    <h1>💳 PaySecure</h1>

    <h3>
    Digital Payment Management Platform
    </h3>

    <p>
    Secure • Fast • Reliable
    </p>

    </div>

    """,
    unsafe_allow_html=True
    )


    st.write("")


    # CARD

    st.subheader("💳 Your Card")


    st.markdown(
    """
    <div style="
    background:linear-gradient(135deg,#141e30,#243b55);
    padding:25px;
    border-radius:20px;
    color:white;
    width:380px;
    ">

    <h2>VISA</h2>

    <h2>
    **** **** **** 1111
    </h2>

    <br>

    <h4>
    SARTHAK RANA
    </h4>

    <p>
    Valid Thru 12/29
    </p>

    </div>
    """,
    unsafe_allow_html=True
    )


    st.divider()


    # METRICS


    c1,c2,c3,c4 = st.columns(4)


    c1.metric(
        "💳 Total Cards",
        "10"
    )

    c2.metric(
        "💰 Balance",
        "₹2.45L"
    )

    c3.metric(
        "💸 Transactions",
        "53"
    )

    c4.metric(
        "🛡 Security",
        "98%"
    )



    st.divider()


    st.subheader("⚡ System Health")


    a,b,c = st.columns(3)


    a.success(
        "🟢 Payment Service"
    )

    b.success(
        "🟢 MongoDB"
    )

    c.success(
        "🟢 API Gateway"
    )


    st.divider()



    st.subheader(
        "📈 Payment Analytics"
    )


    chart = pd.DataFrame(
    {
        "Month":
        [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May"
        ],

        "Payments":
        [
        20,
        40,
        55,
        70,
        90
        ]
    })


    st.bar_chart(
        chart,
        x="Month",
        y="Payments"
    )



    st.divider()


    st.subheader(
        "📜 Recent Transactions"
    )


    df = pd.DataFrame(
    {
        "ID":
        [
        "TXN101",
        "TXN102",
        "TXN103"
        ],

        "Amount":
        [
        "₹500",
        "₹2000",
        "₹700"
        ],

        "Status":
        [
        "Success",
        "Success",
        "Pending"
        ]

    })


    st.dataframe(
        df,
        use_container_width=True
    )




# ==================================================
# SERVICE STATUS
# ==================================================

elif menu=="Service Status":


    st.header("⚡ Service Status")


    if st.button("Check Service"):

        try:

            r=requests.get(
                BASE_URL+"/status"
            )

            st.success(
                r.text
            )

        except Exception as e:

            st.error(e)



# ==================================================
# ADD CARD
# ==================================================

elif menu=="Add Card":


    st.header("💳 Add New Card")


    name=st.text_input(
        "Card Holder Name"
    )

    number=st.text_input(
        "Card Number"
    )

    cardtype=st.selectbox(
        "Card Type",
        [
        "VISA",
        "MASTERCARD",
        "RUPAY"
        ]
    )

    cvv=st.text_input(
        "CVV",
        type="password"
    )

    balance=st.number_input(
        "Balance"
    )


    if st.button("Add Card"):


        data={

        "cardHolder":name,
        "cardNumber":number,
        "cardType":cardtype,
        "cvv":cvv,
        "balance":balance

        }


        try:

            r=requests.post(
            BASE_URL+"/addcard",
            json=data
            )

            st.success(
            "Card Added Successfully"
            )

            st.json(
            r.json()
            )

        except Exception as e:

            st.error(e)



# ==================================================
# VIEW CARDS
# ==================================================

elif menu=="View All Cards":


    st.header("📋 All Cards")


    if st.button("Load Cards"):


        try:

            r=requests.get(
            BASE_URL+"/allcards"
            )


            df=pd.DataFrame(
            r.json()
            )


            st.dataframe(
            df,
            use_container_width=True
            )


        except Exception as e:

            st.error(e)




# ==================================================
# INITIATE PAYMENT
# ==================================================

elif menu=="Initiate Payment":


    st.header("💰 Make Payment")


    card=st.text_input(
    "Card Number"
    )


    cvv=st.text_input(
    "CVV",
    type="password"
    )


    amount=st.number_input(
    "Amount"
    )


    if st.button("Process Payment"):


        payload={

        "cardNumber":card,
        "cvv":cvv,
        "amount":amount

        }


        try:

            r=requests.post(
            BASE_URL+"/initiate",
            json=payload
            )

            st.success(
            "Payment Completed"
            )

            st.json(
            r.json()
            )


        except Exception as e:

            st.error(e)



# ==================================================
# OTHER FEATURES
# ==================================================


elif menu=="Verify OTP":

    st.header("🔐 Verify OTP")

    st.text_input("Transaction ID")
    st.text_input("OTP")

    st.button("Verify")



elif menu=="Top Up Card":

    st.header("⬆ Top Up")

    st.text_input("Card Number")
    st.number_input("Amount")

    st.button("Top Up")



elif menu=="Transaction History":

    st.header("📜 History")

    st.info(
    "Transaction history will appear here"
    )



elif menu=="Refund":

    st.header("💵 Refund")

    st.text_input(
    "Transaction ID"
    )

    st.button("Refund")



elif menu=="Cancel Transaction":

    st.header("❌ Cancel")

    st.text_input(
    "Transaction ID"
    )

    st.button("Cancel")



elif menu=="Fraud Check":

    st.header("🛡 Fraud Detection")

    st.text_input(
    "Transaction ID"
    )

    st.button(
    "Check Fraud"
    )



# ----------------------------
# FOOTER
# ----------------------------


st.divider()


st.caption(
"Developed by Sarthak Rana | AI & ML | PIET | DevOps Internship Project"
)
