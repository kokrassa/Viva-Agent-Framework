using System.ComponentModel;
using System.Text.Json.Serialization;

namespace AgentBasics.Models;

/// <summary>
/// Structured output model for extracting payment request details from natural language.
/// Used with ChatResponseFormat.ForJsonSchema&lt;PaymentRequest&gt;() for typed agent responses.
/// </summary>
public class PaymentRequest
{
    [JsonPropertyName("recipientName")]
    [Description("The name of the person or business to pay")]
    public string RecipientName { get; set; } = string.Empty;

    [JsonPropertyName("amount")]
    [Description("The payment amount")]
    public decimal Amount { get; set; }

    [JsonPropertyName("currency")]
    [Description("The currency code (e.g., EUR, USD, GBP)")]
    public string Currency { get; set; } = "EUR";

    [JsonPropertyName("description")]
    [Description("A description or reference for the payment")]
    public string Description { get; set; } = string.Empty;

    [JsonPropertyName("urgency")]
    [Description("The urgency level: 'normal', 'urgent', or 'scheduled'")]
    public string Urgency { get; set; } = "normal";

    [JsonPropertyName("confidence")]
    [Description("How confident the extraction is, from 0.0 to 1.0")]
    public double Confidence { get; set; }

    public override string ToString()
    {
        return $"""
            ┌─────────────────────────────────────┐
            │ Extracted Payment Request           │
            ├─────────────────────────────────────┤
            │ Recipient:   {RecipientName,-22}    │
            │ Amount:      {Currency} {Amount,-18}│
            │ Description: {Description,-22}      │
            │ Urgency:     {Urgency,-22}          │
            │ Confidence:  {Confidence:P0,-22}    │
            └─────────────────────────────────────┘
            """;
    }
}
