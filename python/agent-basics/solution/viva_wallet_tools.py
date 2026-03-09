"""
Digital wallet domain functions for the VivaWallet demo.
These functions simulate a real digital wallet platform's backend services.
"""

import random
from dataclasses import dataclass
from datetime import datetime


@dataclass
class WalletAccount:
    id: str
    owner_name: str
    balance: float
    currency: str
    last_updated: str


@dataclass
class TransactionRecord:
    id: str
    type: str
    counterparty_name: str
    amount: float
    currency: str
    description: str
    date: str
    status: str


class VivaWalletTools:
    """Digital wallet domain functions exposed as tools to the AI agent."""

    # ═══════════════════════════════════════════════════════════════════
    # Mock Data - Fictional accounts and transactions
    # ═══════════════════════════════════════════════════════════════════

    _wallets = {
        "WALL001": WalletAccount("WALL001", "Demo User", 1250.75, "EUR", "2026-02-17 09:30"),
        "DEFAULT": WalletAccount("DEFAULT", "Guest User", 340.00, "EUR", "2026-02-17 08:15")
    }

    _transactions = [
        TransactionRecord("TXN001", "payment",  "Athens Electric Co.",  85.40,  "EUR", "Monthly electricity bill",       "2026-02-15", "completed"),
        TransactionRecord("TXN002", "received", "Maria Papadopoulos",  200.00, "EUR", "Rent share - February",          "2026-02-14", "completed"),
        TransactionRecord("TXN003", "refund",   "TechStore Greece",    45.99,  "EUR", "Refund for returned headphones",  "2026-02-12", "completed"),
        TransactionRecord("TXN004", "payment",  "Cosmote Mobile",      32.50,  "EUR", "Mobile phone plan",              "2026-02-10", "completed"),
        TransactionRecord("TXN005", "top-up",   "Bank Transfer",       500.00, "EUR", "Wallet top-up from bank account", "2026-02-08", "completed"),
        TransactionRecord("TXN006", "fee",      "VivaWallet",          1.50,   "EUR", "Monthly account maintenance fee", "2026-02-01", "completed")
    ]

    _loan_interest_rates = {
        6:  5.9,
        12: 7.2,
        24: 8.5,
        36: 9.8
    }

    # ═══════════════════════════════════════════════════════════════════
    # Agent Functions - These are exposed as tools to the AI agent
    # ═══════════════════════════════════════════════════════════════════

    def get_wallet_balance(self, customer_id: str = "DEFAULT") -> str:
        """Gets the current wallet balance, currency, and last activity timestamp for a customer."""
        wallet = self._wallets.get(customer_id.upper(), self._wallets["DEFAULT"])

        return (
            f"╔══════════════════════════════════════════════════════════════════╗\n"
            f"║ 💳 WALLET BALANCE                                                ║\n"
            f"╠══════════════════════════════════════════════════════════════════╣\n"
            f"║                                                                  ║\n"
            f"║   Owner:         {wallet.owner_name:<46} ║\n"
            f"║   Wallet ID:     {wallet.id:<46} ║\n"
            f"║   Balance:       {wallet.currency} {wallet.balance:<42.2f} ║\n"
            f"║   Last Updated:  {wallet.last_updated:<46} ║\n"
            f"║                                                                  ║\n"
            f"╚══════════════════════════════════════════════════════════════════╝"
        )

    def get_transaction_history(self, customer_id: str = "DEFAULT") -> str:
        """Retrieves the recent transaction history for a customer's wallet, showing payments, receipts, refunds, and fees."""
        result = (
            f"╔══════════════════════════════════════════════════════════════════╗\n"
            f"║ TRANSACTION HISTORY - Wallet: {customer_id:<34} ║\n"
            f"╠══════════════════════════════════════════════════════════════════╣\n"
        )

        type_emoji = {
            "payment":  "💸",
            "received": "💰",
            "refund":   "🔄",
            "top-up":   "➕",
            "fee":      "📋"
        }

        for txn in self._transactions:
            emoji = type_emoji.get(txn.type, "❓")
            sign = "-" if txn.type in ("payment", "fee") else "+"
            result += f"║ {emoji} {txn.id}: {sign}{txn.currency} {txn.amount:.2f}  {txn.counterparty_name}  ({txn.date}) - {txn.status.upper()}\n"

        result += "╚══════════════════════════════════════════════════════════════════╝"
        return result

    def make_payment(self, recipient_name: str, amount: float, description: str) -> str:
        """Makes a payment from the customer's wallet to a recipient. This action requires customer approval before execution."""
        if not recipient_name or not recipient_name.strip():
            return "❌ Recipient name is required."

        if amount <= 0 or amount > 5000:
            return "❌ Invalid payment amount. Please enter an amount between €0.01 and €5,000.00."

        txn_id = f"TXN{random.randint(10000, 99999)}"
        wallet = self._wallets["DEFAULT"]
        new_balance = wallet.balance - amount
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        return (
            f"╔══════════════════════════════════════════════════════════════════╗\n"
            f"║ ✅ PAYMENT CONFIRMED                                             ║\n"
            f"╠══════════════════════════════════════════════════════════════════╣\n"
            f"║                                                                  ║\n"
            f"║   Transaction ID:  {txn_id:<44} ║\n"
            f"║   Recipient:       {recipient_name:<44} ║\n"
            f"║   Amount:          €{amount:<43.2f} ║\n"
            f"║   Description:     {description:<44} ║\n"
            f"║   Status:          {'Completed':<44} ║\n"
            f"║   Timestamp:       {timestamp:<44} ║\n"
            f"║                                                                  ║\n"
            f"║   💰 New balance:  €{new_balance:<43.2f} ║\n"
            f"║                                                                  ║\n"
            f"╚══════════════════════════════════════════════════════════════════╝"
        )

    def request_loan(self, amount: float, purpose: str, term_months: int) -> str:
        """Submits a loan request on behalf of the customer. Returns estimated loan terms and monthly payment."""
        if amount < 100 or amount > 50000:
            return "❌ Invalid loan amount. Please request between €100 and €50,000."

        if term_months not in self._loan_interest_rates:
            return "❌ Invalid term. Please choose 6, 12, 24, or 36 months."

        interest_rate = self._loan_interest_rates[term_months]
        total_repayment = amount * (1 + interest_rate / 100)
        monthly_payment = total_repayment / term_months
        loan_ref = f"LOAN{random.randint(10000, 99999)}"

        return (
            f"╔══════════════════════════════════════════════════════════════════╗\n"
            f"║ 📋 LOAN REQUEST SUBMITTED                                        ║\n"
            f"╠══════════════════════════════════════════════════════════════════╣\n"
            f"║                                                                  ║\n"
            f"║   Loan Reference:   {loan_ref:<43} ║\n"
            f"║   Amount:           €{amount:<42.2f} ║\n"
            f"║   Purpose:          {purpose:<44} ║\n"
            f"║   Term:             {term_months} months{'':<37} ║\n"
            f"║   Interest Rate:    {interest_rate:.1f}% APR{'':<37} ║\n"
            f"║   Monthly Payment:  €{monthly_payment:<42.2f} ║\n"
            f"║   Total Repayment:  €{total_repayment:<42.2f} ║\n"
            f"║                                                                  ║\n"
            f"║   Status: Under Review (approval within 24 hours)                ║\n"
            f"║   Indicative terms only. Final terms subject to credit review.   ║\n"
            f"║                                                                  ║\n"
            f"╚══════════════════════════════════════════════════════════════════╝"
        )
