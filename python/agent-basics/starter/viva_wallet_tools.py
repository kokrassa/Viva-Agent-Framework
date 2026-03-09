# ═══════════════════════════════════════════════════════════════════════════
# VivaWallet Tools - Step 3
# ═══════════════════════════════════════════════════════════════════════════
#
# These functions will be exposed as tools to the AI agent.
# Each function simulates a real digital wallet backend operation.
#
# ═══════════════════════════════════════════════════════════════════════════


class VivaWalletTools:
    """Digital wallet domain functions exposed as tools to the AI agent."""

    # ═══════════════════════════════════════════════════════════════════
    # TODO: Implement these functions for Step 3
    # ═══════════════════════════════════════════════════════════════════

    def get_wallet_balance(self, customer_id: str = "DEFAULT") -> str:
        """Gets the current wallet balance, currency, and last activity timestamp for a customer.

        TODO: Return the customer's wallet balance
        Mock data:
        - WALL001: Demo User, EUR 1,250.75, last updated 2026-02-17 09:30
        - DEFAULT: Guest User, EUR 340.00, last updated 2026-02-17 08:15
        """
        raise NotImplementedError("Implement get_wallet_balance()")

    def get_transaction_history(self, customer_id: str = "DEFAULT") -> str:
        """Retrieves the recent transaction history for a customer's wallet, showing payments, receipts, refunds, and fees.

        TODO: Return list of recent transactions with type, amount, and status
        Transaction types: payment, received, refund, top-up, fee
        Include 5-6 sample transactions with realistic data
        """
        raise NotImplementedError("Implement get_transaction_history()")

    def make_payment(self, recipient_name: str, amount: float, description: str) -> str:
        """Makes a payment from the customer's wallet to a recipient. This action requires customer approval before execution.

        TODO: Process the payment and return confirmation
        Validate: recipient_name is not empty, amount is valid (0.01-5000)
        Generate a transaction ID and return confirmation with new balance
        """
        raise NotImplementedError("Implement make_payment()")

    def request_loan(self, amount: float, purpose: str, term_months: int) -> str:
        """Submits a loan request on behalf of the customer. Returns estimated loan terms and monthly payment.

        TODO: Process the loan request and return estimated terms
        Validate: amount (100-50000), term_months (6, 12, 24, or 36)
        Interest rates: 6mo=5.9%, 12mo=7.2%, 24mo=8.5%, 36mo=9.8%
        Calculate monthly payment and total repayment
        """
        raise NotImplementedError("Implement request_loan()")
