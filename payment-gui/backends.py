"""Two interchangeable backends for the PaySecure dashboard.

* ``HttpBackend`` calls the Spring Boot payment service (``/payment/...``).
* ``DemoBackend`` mirrors that service's rules in memory so the dashboard can run on
  its own (for example on Streamlit Community Cloud). It only ever holds
  test cards that it creates itself and never stores real card data.

Both raise ``BackendError`` with a readable message when an operation is refused.
"""

from __future__ import annotations

import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

import requests


class BackendError(RuntimeError):
    pass


# --------------------------------------------------------------------------- HTTP
class HttpBackend:
    mode = "live"

    def __init__(self, base_url: str, timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _call(self, method: str, path: str, **kwargs: Any) -> Any:
        try:
            r = requests.request(method, f"{self.base_url}{path}", timeout=self.timeout, **kwargs)
        except requests.exceptions.RequestException as exc:
            raise BackendError(f"Payment service unreachable at {self.base_url}: {type(exc).__name__}") from exc
        if not r.ok:
            raise BackendError(r.text or f"HTTP {r.status_code}")
        try:
            return r.json()
        except ValueError:
            return r.text

    def status(self) -> str:
        return str(self._call("GET", "/status"))

    def add_card(self, holder: str, card_type: str, balance: float) -> dict:
        number = _demo_number(card_type)
        card = {"cardHolder": holder, "cardNumber": number, "cardType": card_type, "cvv": "123", "balance": balance}
        return self._call("POST", "/addcard", json=card)

    def cards(self) -> list[dict]:
        return list(self._call("GET", "/allcards") or [])

    def initiate(self, card_number: str, card_type: str, cvv: str, amount: float) -> dict:
        body = {"cardNumber": card_number, "cardType": card_type, "cvv": cvv, "amount": amount}
        return self._call("POST", "/initiate", json=body)

    def verify(self, transaction_id: str, otp: str) -> dict:
        return self._call("POST", "/verify", json={"transactionId": transaction_id, "otp": otp})

    def top_up(self, card_number: str, amount: float) -> dict:
        body = {"cardNumber": card_number, "amount": amount, "updatedBy": "dashboard"}
        return self._call("PUT", "/topupcard", json=body)

    def history(self, card_number: str) -> list[dict]:
        return list(self._call("GET", f"/history/{card_number}") or [])

    def transactions(self) -> list[dict]:
        rows: list[dict] = []
        for card in self.cards():
            rows.extend(self.history(card.get("cardNumber", "")))
        return rows

    def transaction_status(self, transaction_id: str) -> str:
        return str(self._call("GET", f"/status/{transaction_id}"))

    def refund(self, transaction_id: str) -> dict:
        return self._call("POST", "/refund", data=transaction_id, headers={"Content-Type": "text/plain"})

    def cancel(self, transaction_id: str) -> str:
        return str(self._call("POST", f"/cancel/{transaction_id}"))

    def fraud_check(self, transaction_id: str) -> bool:
        return bool(self._call("GET", f"/fraud-check/{transaction_id}"))


# --------------------------------------------------------------------------- Demo
_PREFIX = {"VISA": "4000 0000 0000", "MASTERCARD": "5200 0000 0000", "RUPAY": "6070 0000 0000"}


def _demo_number(card_type: str) -> str:
    return f"{_PREFIX.get(card_type, '4000 0000 0000')} {random.randint(0, 9999):04d}"


@dataclass
class _Txn:
    id: str
    card_number: str
    amount: float
    status: str
    created_at: datetime
    otp: str
    otp_expires: datetime

    def public(self) -> dict:
        return {
            "id": self.id,
            "cardNumber": self.card_number,
            "amount": self.amount,
            "status": self.status,
            "createdAt": self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }


@dataclass
class DemoBackend:
    """In-memory copy of the PaymentService rules. One instance per browser session."""

    mode = "demo"
    cards_by_number: dict[str, dict] = field(default_factory=dict)
    txns: dict[str, _Txn] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for holder, ctype, balance in (("Demo User", "VISA", 25_000.0), ("Test Account", "RUPAY", 8_000.0)):
            self.add_card(holder, ctype, balance)

    def status(self) -> str:
        return "Payment Service is up and running! (demo mode, in-memory)"

    def add_card(self, holder: str, card_type: str, balance: float) -> dict:
        if not holder.strip():
            raise BackendError("Card holder name is required")
        if balance < 0:
            raise BackendError("Balance cannot be negative")
        number = _demo_number(card_type)
        while number in self.cards_by_number:
            number = _demo_number(card_type)
        card = {
            "cardNumber": number,
            "cardHolder": holder.strip(),
            "cardType": card_type,
            "cvv": "123",
            "balance": round(float(balance), 2),
            "status": "active",
        }
        self.cards_by_number[number] = card
        return dict(card)

    def cards(self) -> list[dict]:
        return [dict(c) for c in self.cards_by_number.values()]

    def _card(self, number: str) -> dict:
        card = self.cards_by_number.get(number)
        if card is None:
            raise BackendError("Invalid card number")
        return card

    def initiate(self, card_number: str, card_type: str, cvv: str, amount: float) -> dict:
        card = self._card(card_number)
        if card["cvv"] != cvv:
            raise BackendError("Invalid CVV")
        if amount <= 0:
            raise BackendError("Amount must be greater than zero")
        if card["balance"] < amount:
            raise BackendError("Insufficient balance")
        if card["cardType"].upper() != card_type.upper():
            raise BackendError("Card type mismatch")
        now = datetime.now()
        txn = _Txn(
            id=uuid.uuid4().hex[:24],
            card_number=card_number,
            amount=round(float(amount), 2),
            status="pending",
            created_at=now,
            otp=f"{random.randint(0, 999_999):06d}",
            otp_expires=now + timedelta(minutes=5),
        )
        self.txns[txn.id] = txn
        return {**txn.public(), "otp": txn.otp}

    def _txn(self, transaction_id: str) -> _Txn:
        txn = self.txns.get(transaction_id.strip())
        if txn is None:
            raise BackendError("Invalid transaction ID")
        return txn

    def verify(self, transaction_id: str, otp: str) -> dict:
        txn = self._txn(transaction_id)
        if txn.status != "pending":
            raise BackendError(f"Transaction is already {txn.status}")
        if otp.strip() != txn.otp or datetime.now() > txn.otp_expires:
            raise BackendError("Invalid or expired OTP")
        card = self._card(txn.card_number)
        if card["balance"] < txn.amount:
            raise BackendError("Insufficient balance")
        card["balance"] = round(card["balance"] - txn.amount, 2)
        txn.status = "approved"
        return txn.public()

    def top_up(self, card_number: str, amount: float) -> dict:
        if amount <= 0:
            raise BackendError("Top-up amount must be greater than zero")
        card = self._card(card_number)
        card["balance"] = round(card["balance"] + float(amount), 2)
        return dict(card)

    def history(self, card_number: str) -> list[dict]:
        return [t.public() for t in self.txns.values() if t.card_number == card_number]

    def transactions(self) -> list[dict]:
        return [t.public() for t in self.txns.values()]

    def transaction_status(self, transaction_id: str) -> str:
        return self._txn(transaction_id).status

    def refund(self, transaction_id: str) -> dict:
        txn = self._txn(transaction_id)
        if txn.status != "approved":
            raise BackendError("Only approved transactions can be refunded")
        card = self._card(txn.card_number)
        card["balance"] = round(card["balance"] + txn.amount, 2)
        txn.status = "refunded"
        return txn.public()

    def cancel(self, transaction_id: str) -> str:
        txn = self._txn(transaction_id)
        if txn.status != "pending":
            raise BackendError("Only pending transactions can be canceled")
        txn.status = "canceled"
        return "Transaction canceled successfully"

    def fraud_check(self, transaction_id: str) -> bool:
        if not transaction_id.strip():
            raise BackendError("Transaction ID cannot be null or empty")
        # Same rule as PaymentService.checkForFraud
        return "fraud" in transaction_id.lower()
