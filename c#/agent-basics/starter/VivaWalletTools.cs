// ═══════════════════════════════════════════════════════════════════════════
// VivaWallet Tools - Step 3
// ═══════════════════════════════════════════════════════════════════════════
//
// These functions will be exposed as tools to the AI agent.
// Use the [Description] attribute to help the AI understand what each function does.
//
// ═══════════════════════════════════════════════════════════════════════════

using System.ComponentModel;

namespace AgentBasics.Starter;

public static class VivaWalletTools
{
    // ═══════════════════════════════════════════════════════════════════
    // TODO: Implement these functions for Step 3
    // ═══════════════════════════════════════════════════════════════════

    /// <summary>
    /// Gets the current wallet balance for a customer.
    /// </summary>
    [Description("Gets the current wallet balance, currency, and last activity timestamp for a customer")]
    public static string GetWalletBalance(
        [Description("The customer/wallet ID (use 'DEFAULT' for demo)")] string customerId = "DEFAULT")
    {
        // TODO: Return the customer's wallet balance
        // Mock data:
        // - WALL001: Demo User, EUR 1,250.75, last updated 2026-02-17 09:30
        // - DEFAULT: Guest User, EUR 340.00, last updated 2026-02-17 08:15

        throw new NotImplementedException("Implement GetWalletBalance()");
    }

    /// <summary>
    /// Retrieves recent transaction history for a customer's wallet.
    /// </summary>
    [Description("Retrieves the recent transaction history for a customer's wallet, showing payments, receipts, refunds, and fees")]
    public static string GetTransactionHistory(
        [Description("The customer/wallet ID (use 'DEFAULT' for demo)")] string customerId = "DEFAULT")
    {
        // TODO: Return list of recent transactions with type, amount, and status
        // Transaction types: payment, received, refund, top-up, fee
        // Include 5-6 sample transactions with realistic data

        throw new NotImplementedException("Implement GetTransactionHistory()");
    }

    /// <summary>
    /// Makes a payment from the customer's wallet. This should require approval!
    /// </summary>
    [Description("Makes a payment from the customer's wallet to a recipient. This action requires customer approval before execution.")]
    public static string MakePayment(
        [Description("The name of the payment recipient")] string recipientName,
        [Description("The payment amount in euros")] decimal amount,
        [Description("A description or reference for the payment")] string description)
    {
        // TODO: Process the payment and return confirmation
        // Validate: recipientName is not empty, amount is valid (0.01-5000)
        // Generate a transaction ID and return confirmation with new balance

        throw new NotImplementedException("Implement MakePayment()");
    }

    /// <summary>
    /// Submits a loan request with estimated terms.
    /// </summary>
    [Description("Submits a loan request on behalf of the customer. Returns estimated loan terms and monthly payment.")]
    public static string RequestLoan(
        [Description("The requested loan amount in euros")] decimal amount,
        [Description("The purpose of the loan (e.g., 'home improvement', 'education', 'personal')")] string purpose,
        [Description("The desired repayment term in months (6, 12, 24, or 36)")] int termMonths)
    {
        // TODO: Process the loan request and return estimated terms
        // Validate: amount (100-50000), termMonths (6, 12, 24, or 36)
        // Interest rates: 6mo=5.9%, 12mo=7.2%, 24mo=8.5%, 36mo=9.8%
        // Calculate monthly payment and total repayment

        throw new NotImplementedException("Implement RequestLoan()");
    }
}
