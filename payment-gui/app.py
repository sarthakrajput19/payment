"""PaySecure: Streamlit dashboard for the Spring Boot payment service.

Live mode:  set PAYMENT_API_URL (for example http://payment-service:8088/payment in
            docker compose) and the dashboard calls the Java service.
Demo mode:  when PAYMENT_API_URL is unset or unreachable, an in-memory copy of the
            service rules runs inside the app (see backends.py). Used for the hosted demo.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backends import BackendError, DemoBackend, HttpBackend  # noqa: E402

st.set_page_config(page_title="PaySecure", page_icon="💳", layout="wide")

st.markdown(
    """
<style>
[data-testid="stSidebar"]{background:#111827;}
[data-testid="stSidebar"] *{color:#e5e7eb;}
.pay-hero{background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);padding:26px 30px;border-radius:18px;color:#fff;margin-bottom:8px}
.pay-hero h1{margin:0;color:#fff}
.pay-card{background:linear-gradient(135deg,#141e30,#243b55);padding:22px;border-radius:18px;color:#fff;max-width:380px}
.pay-card h2,.pay-card h4,.pay-card p{color:#fff;margin:4px 0}
</style>
""",
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- backend
@st.cache_data(ttl=30, show_spinner=False)
def _reachable(url: str) -> bool:
    try:
        return requests.get(f"{url.rstrip('/')}/status", timeout=3).ok
    except requests.exceptions.RequestException:
        return False


def get_backend():
    url = os.environ.get("PAYMENT_API_URL", "").strip()
    if url and _reachable(url):
        return HttpBackend(url)
    if "demo_backend" not in st.session_state:
        st.session_state.demo_backend = DemoBackend()
    return st.session_state.demo_backend


backend = get_backend()


def run(action, *args):
    """Call the backend and show a readable error instead of a traceback."""
    try:
        return action(*args), None
    except BackendError as exc:
        return None, str(exc)


def money(value) -> str:
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return str(value)


def card_options() -> dict[str, dict]:
    cards, err = run(backend.cards)
    if err:
        st.error(err)
        return {}
    return {f"{c['cardNumber']} · {c.get('cardHolder', '')} · {c.get('cardType', '')}": c for c in cards}


# --------------------------------------------------------------------------- sidebar
st.sidebar.title("💳 PaySecure")
st.sidebar.write("Payment Management System\n\nDevOps Internship Project")
menu = st.sidebar.radio(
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
        "Fraud Check",
    ],
)

if backend.mode == "demo":
    st.info(
        "**Demo mode.** This page runs an in-memory copy of the payment service rules. "
        "Only generated test cards are used, data lives in your browser session only, "
        "and no real money moves. Test card CVV: **123**. "
        "Never enter real card details here.",
        icon="🧪",
    )

# --------------------------------------------------------------------------- pages
if menu == "🏠 Dashboard":
    st.markdown(
        "<div class='pay-hero'><h1>💳 PaySecure</h1><h3>Digital Payment Management Platform</h3>"
        "<p>Spring Boot · MongoDB · Docker · Streamlit</p></div>",
        unsafe_allow_html=True,
    )
    cards, err1 = run(backend.cards)
    txns, err2 = run(backend.transactions)
    if err1 or err2:
        st.error(err1 or err2)
        st.stop()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💳 Cards", len(cards))
    c2.metric("💰 Total balance", money(sum(float(c.get("balance") or 0) for c in cards)))
    c3.metric("💸 Transactions", len(txns))
    c4.metric("⏳ Pending", sum(1 for t in txns if t.get("status") == "pending"))

    if cards:
        first = cards[0]
        st.subheader("Your card")
        st.markdown(
            f"<div class='pay-card'><h2>{first.get('cardType', '')}</h2>"
            f"<h2>•••• •••• •••• {str(first.get('cardNumber', ''))[-4:]}</h2>"
            f"<h4>{first.get('cardHolder', '')}</h4><p>Balance {money(first.get('balance'))}</p></div>",
            unsafe_allow_html=True,
        )

    st.subheader("Recent transactions")
    if txns:
        st.dataframe(pd.DataFrame(txns).iloc[::-1], width="stretch", hide_index=True)
        status_counts = pd.DataFrame(txns)["status"].value_counts()
        st.bar_chart(status_counts)
    else:
        st.caption("No transactions yet. Start one from **Initiate Payment**.")

elif menu == "Service Status":
    st.header("⚡ Service Status")
    status, err = run(backend.status)
    if err:
        st.error(err)
    else:
        st.success(status)
    st.caption(f"Mode: **{backend.mode}**")

elif menu == "Add Card":
    st.header("💳 Add New Card")
    st.caption("A test card number is generated for you. CVV for every test card is 123.")
    with st.form("add_card"):
        name = st.text_input("Card holder name")
        cardtype = st.selectbox("Card type", ["VISA", "MASTERCARD", "RUPAY"])
        balance = st.number_input("Opening balance (₹)", min_value=0.0, value=10_000.0, step=500.0)
        submitted = st.form_submit_button("Add card")
    if submitted:
        card, err = run(backend.add_card, name, cardtype, balance)
        if err:
            st.error(err)
        else:
            st.success(f"Card added: {card['cardNumber']}")
            st.json({k: v for k, v in card.items() if k != "cvv"})

elif menu == "View All Cards":
    st.header("📋 All Cards")
    cards, err = run(backend.cards)
    if err:
        st.error(err)
    elif cards:
        df = pd.DataFrame(cards).drop(columns=["cvv", "id"], errors="ignore")
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.caption("No cards yet.")

elif menu == "Initiate Payment":
    st.header("💰 Make Payment")
    options = card_options()
    if options:
        with st.form("pay"):
            label = st.selectbox("Card", list(options))
            cvv = st.text_input("CVV", type="password", max_chars=4, help="Test cards use 123")
            amount = st.number_input("Amount (₹)", min_value=1.0, value=500.0, step=50.0)
            submitted = st.form_submit_button("Process payment")
        if submitted:
            card = options[label]
            txn, err = run(backend.initiate, card["cardNumber"], card["cardType"], cvv, amount)
            if err:
                st.error(err)
            else:
                st.session_state.last_txn = txn.get("id")
                st.success(f"Payment initiated. Transaction ID: `{txn.get('id')}` (status: {txn.get('status')})")
                if "otp" in txn:
                    st.info(f"📱 Simulated SMS: your OTP is **{txn['otp']}** (valid 5 minutes). Verify it on **Verify OTP**.")
                else:
                    st.info("The OTP is printed in the payment service log (simulated SMS).")

elif menu == "Verify OTP":
    st.header("🔐 Verify OTP")
    with st.form("verify"):
        tid = st.text_input("Transaction ID", value=st.session_state.get("last_txn", ""))
        otp = st.text_input("OTP", max_chars=6)
        submitted = st.form_submit_button("Verify")
    if submitted:
        txn, err = run(backend.verify, tid, otp)
        if err:
            st.error(err)
        else:
            st.success(f"Payment approved: {money(txn.get('amount'))}")

elif menu == "Top Up Card":
    st.header("⬆ Top Up")
    options = card_options()
    if options:
        with st.form("topup"):
            label = st.selectbox("Card", list(options))
            amount = st.number_input("Amount (₹)", min_value=1.0, value=1_000.0, step=100.0)
            submitted = st.form_submit_button("Top up")
        if submitted:
            card, err = run(backend.top_up, options[label]["cardNumber"], amount)
            if err:
                st.error(err)
            else:
                st.success(f"New balance: {money(card.get('balance'))}")

elif menu == "Transaction History":
    st.header("📜 History")
    options = card_options()
    if options:
        label = st.selectbox("Card", list(options))
        rows, err = run(backend.history, options[label]["cardNumber"])
        if err:
            st.error(err)
        elif rows:
            st.dataframe(pd.DataFrame(rows).iloc[::-1], width="stretch", hide_index=True)
        else:
            st.caption("No transactions for this card yet.")

elif menu == "Refund":
    st.header("💵 Refund")
    tid = st.text_input("Transaction ID", value=st.session_state.get("last_txn", ""))
    if st.button("Refund"):
        txn, err = run(backend.refund, tid)
        if err:
            st.error(err)
        else:
            st.success(f"Refunded {money(txn.get('amount'))}")

elif menu == "Cancel Transaction":
    st.header("❌ Cancel")
    tid = st.text_input("Transaction ID", value=st.session_state.get("last_txn", ""))
    if st.button("Cancel transaction"):
        msg, err = run(backend.cancel, tid)
        if err:
            st.error(err)
        else:
            st.success(msg)

elif menu == "Fraud Check":
    st.header("🛡 Fraud Detection")
    st.caption("Rule-based check from the service: an ID containing 'fraud' is flagged.")
    tid = st.text_input("Transaction ID", value=st.session_state.get("last_txn", ""))
    if st.button("Check fraud"):
        flagged, err = run(backend.fraud_check, tid)
        if err:
            st.error(err)
        elif flagged:
            st.warning("⚠ Suspicious transaction")
        else:
            st.success("✅ No fraud detected")

st.divider()
st.caption("Developed by Sarthak Rana | AI & ML | PIET | DevOps Internship Project")
