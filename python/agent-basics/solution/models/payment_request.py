"""
Structured output model for extracting payment request details from natural language.
Used with Azure OpenAI's JSON schema response format for typed agent responses.
"""


class PaymentRequest:
    """Structured output model for payment request extraction."""

    def __init__(
        self,
        recipient_name: str = "",
        amount: float = 0.0,
        currency: str = "EUR",
        description: str = "",
        urgency: str = "normal",
        confidence: float = 0.0
    ):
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
