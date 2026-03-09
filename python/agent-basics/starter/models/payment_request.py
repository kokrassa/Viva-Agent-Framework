# ═══════════════════════════════════════════════════════════════════════════
# Payment Request Model - Step 4 (Structured Output)
# ═══════════════════════════════════════════════════════════════════════════
#
# This model is used to extract structured payment request data from natural language.
# The AI agent will parse user input and populate these fields.
#
# Usage:
#   response_format={
#       "type": "json_schema",
#       "json_schema": {
#           "name": "PaymentRequest",
#           "strict": True,
#           "schema": PaymentRequest.json_schema()
#       }
#   }
#
# ═══════════════════════════════════════════════════════════════════════════


class PaymentRequest:
    """Structured output model for extracting payment request details from natural language."""

    # TODO: Add properties and implement json_schema()

    def __init__(
        self,
        recipient_name: str = "",
        amount: float = 0.0,
        currency: str = "EUR",
        description: str = "",
        urgency: str = "normal",
        confidence: float = 0.0
    ):
        """
        Args:
            recipient_name: The name of the person or business to pay
            amount: The payment amount
            currency: The currency code (e.g., EUR, USD, GBP)
            description: A description or reference for the payment
            urgency: The urgency level: 'normal', 'urgent', or 'scheduled'
            confidence: How confident the extraction is, from 0.0 to 1.0
        """
        self.recipient_name = recipient_name
        self.amount = amount
        self.currency = currency
        self.description = description
        self.urgency = urgency
        self.confidence = confidence

    @staticmethod
    def json_schema() -> dict:
        """Returns the JSON schema for structured output extraction."""
        return {
            "type": "object",
            "properties": {
                "recipient_name": {
                    "type": "string",
                    "description": "The name of the person or business to pay"
                },
                "amount": {
                    "type": "number",
                    "description": "The payment amount"
                },
                "currency": {
                    "type": "string",
                    "description": "The currency code (e.g., EUR, USD, GBP)"
                },
                "description": {
                    "type": "string",
                    "description": "A description or reference for the payment"
                },
                "urgency": {
                    "type": "string",
                    "description": "The urgency level: 'normal', 'urgent', or 'scheduled'"
                },
                "confidence": {
                    "type": "number",
                    "description": "How confident the extraction is, from 0.0 to 1.0"
                }
            },
            "required": ["recipient_name", "amount", "currency", "description", "urgency", "confidence"],
            "additionalProperties": False
        }

    @classmethod
    def from_dict(cls, data: dict) -> "PaymentRequest":
        """Create a PaymentRequest from a dictionary."""
        return cls(
            recipient_name=data.get("recipient_name", ""),
            amount=float(data.get("amount", 0.0)),
            currency=data.get("currency", "EUR"),
            description=data.get("description", ""),
            urgency=data.get("urgency", "normal"),
            confidence=float(data.get("confidence", 0.0))
        )

    def __str__(self) -> str:
        """Display the extracted payment request in a formatted string."""
        confidence_pct = f"{self.confidence:.0%}"
        return (
            f"┌─────────────────────────────────────┐\n"
            f"│ Extracted Payment Request            │\n"
            f"├─────────────────────────────────────┤\n"
            f"│ Recipient:   {self.recipient_name:<22} │\n"
            f"│ Amount:      {self.currency} {self.amount:<18} │\n"
            f"│ Description: {self.description:<22} │\n"
            f"│ Urgency:     {self.urgency:<22} │\n"
            f"│ Confidence:  {confidence_pct:<22} │\n"
            f"└─────────────────────────────────────┘"
        )
