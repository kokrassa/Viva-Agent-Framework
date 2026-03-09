// ═══════════════════════════════════════════════════════════════════════════
// Payment Request Model - Step 4 (Structured Output)
// ═══════════════════════════════════════════════════════════════════════════
//
// This model is used to extract structured payment request data from natural language.
// The AI agent will parse user input and populate these fields.
//
// Usage:
//   chatOptions: new ChatOptions
//   {
//       ResponseFormat = ChatResponseFormat.ForJsonSchema<PaymentRequest>()
//   }
//
// ═══════════════════════════════════════════════════════════════════════════

using System.ComponentModel;
using System.Text.Json.Serialization;

namespace AgentBasics.Starter.Models;

/// <summary>
/// Structured output model for extracting payment request details from natural language.
/// </summary>
public class PaymentRequest
{
    // TODO: Add properties with [JsonPropertyName] and [Description] attributes

    /// <summary>
    /// The name of the person or business to pay
    /// </summary>
    [JsonPropertyName("recipientName")]
    [Description("The name of the person or business to pay")]
    public string RecipientName { get; set; } = string.Empty;

    /// <summary>
    /// The payment amount
    /// </summary>
    [JsonPropertyName("amount")]
    [Description("The payment amount")]
    public decimal Amount { get; set; }

    /// <summary>
    /// The currency code (e.g., EUR, USD, GBP)
    /// </summary>
    [JsonPropertyName("currency")]
    [Description("The currency code (e.g., EUR, USD, GBP)")]
    public string Currency { get; set; } = "EUR";

    /// <summary>
    /// A description or reference for the payment
    /// </summary>
    [JsonPropertyName("description")]
    [Description("A description or reference for the payment")]
    public string Description { get; set; } = string.Empty;

    /// <summary>
    /// The urgency level: 'normal', 'urgent', or 'scheduled'
    /// </summary>
    [JsonPropertyName("urgency")]
    [Description("The urgency level: 'normal', 'urgent', or 'scheduled'")]
    public string Urgency { get; set; } = "normal";

    /// <summary>
    /// Confidence score of the extraction (0.0 to 1.0)
    /// </summary>
    [JsonPropertyName("confidence")]
    [Description("How confident the extraction is, from 0.0 to 1.0")]
    public double Confidence { get; set; }

    /// <summary>
    /// Display the extracted payment request in a formatted string.
    /// </summary>
    public override string ToString()
    {
        return $"""
            ┌─────────────────────────────────────┐
            │ Extracted Payment Request            │
            ├─────────────────────────────────────┤
            │ Recipient:   {RecipientName,-22} │
            │ Amount:      {Currency} {Amount,-18} │
            │ Description: {Description,-22} │
            │ Urgency:     {Urgency,-22} │
            │ Confidence:  {Confidence:P0,-22} │
            └─────────────────────────────────────┘
            """;
    }
}
