using System.ComponentModel;

namespace AgentBasics;

/// <summary>
/// Digital wallet domain functions for the VivaWallet demo.
/// These functions simulate a real digital wallet platform's backend services.
/// </summary>
public static class VivaWalletTools
{
    // ═══════════════════════════════════════════════════════════════════
    // Mock Data - Fictional accounts and transactions
    // ═══════════════════════════════════════════════════════════════════

    private static readonly Dictionary<string, WalletAccount> Wallets = new()
    {
        ["WALL001"] = new WalletAccount("WALL001", "Demo User", 1250.75m, "EUR", "2026-02-17 09:30"),
        ["DEFAULT"] = new WalletAccount("DEFAULT", "Guest User", 340.00m, "EUR", "2026-02-17 08:15")
    };

    private static readonly List<TransactionRecord> Transactions = new()
    {
        new TransactionRecord("TXN001", "payment",  "Athens Electric Co.",  85.40m,  "EUR", "Monthly electricity bill",       "2026-02-15", "completed"),
        new TransactionRecord("TXN002", "received", "Maria Papadopoulos",  200.00m, "EUR", "Rent share - February",          "2026-02-14", "completed"),
        new TransactionRecord("TXN003", "refund",   "TechStore Greece",    45.99m,  "EUR", "Refund for returned headphones",  "2026-02-12", "completed"),
        new TransactionRecord("TXN004", "payment",  "Cosmote Mobile",      32.50m,  "EUR", "Mobile phone plan",              "2026-02-10", "completed"),
        new TransactionRecord("TXN005", "top-up",   "Bank Transfer",       500.00m, "EUR", "Wallet top-up from bank account", "2026-02-08", "completed"),
        new TransactionRecord("TXN006", "fee",      "VivaWallet",          1.50m,   "EUR", "Monthly account maintenance fee", "2026-02-01", "completed")
    };

    private static readonly Dictionary<int, decimal> LoanInterestRates = new()
    {
        [6]  = 5.9m,
        [12] = 7.2m,
        [24] = 8.5m,
        [36] = 9.8m
    };

    // ═══════════════════════════════════════════════════════════════════
    // Agent Functions - These are exposed as tools to the AI agent
    // ═══════════════════════════════════════════════════════════════════

    [Description("Gets the current wallet balance, currency, and last activity timestamp for a customer")]
    public static string GetWalletBalance(
        [Description("The customer/wallet ID (use 'DEFAULT' for demo)")] string customerId = "DEFAULT")
    {
        var wallet = Wallets.GetValueOrDefault(customerId.ToUpperInvariant())
                     ?? Wallets["DEFAULT"];

        return $"""
            ╔══════════════════════════════════════════════════════════════════╗
            ║ 💳 WALLET BALANCE                                                ║
            ╠══════════════════════════════════════════════════════════════════╣
            ║                                                                  ║
            ║   Owner:         {wallet.OwnerName,-46} ║
            ║   Wallet ID:     {wallet.Id,-46} ║
            ║   Balance:       {wallet.Currency} {wallet.Balance,-42:F2} ║
            ║   Last Updated:  {wallet.LastUpdated,-46} ║
            ║                                                                  ║
            ╚══════════════════════════════════════════════════════════════════╝
            """;
    }

    [Description("Retrieves the recent transaction history for a customer's wallet, showing payments, receipts, refunds, and fees")]
    public static string GetTransactionHistory(
        [Description("The customer/wallet ID (use 'DEFAULT' for demo)")] string customerId = "DEFAULT")
    {
        var result = $"""
            ╔══════════════════════════════════════════════════════════════════╗
            ║ TRANSACTION HISTORY - Wallet: {customerId,-34} ║
            ╠══════════════════════════════════════════════════════════════════╣

            """;

        foreach (var txn in Transactions)
        {
            var typeEmoji = txn.Type switch
            {
                "payment"  => "💸",
                "received" => "💰",
                "refund"   => "🔄",
                "top-up"   => "➕",
                "fee"      => "📋",
                _          => "❓"
            };

            var sign = txn.Type is "payment" or "fee" ? "-" : "+";

            result += $"""
            ║ {typeEmoji} {txn.Id}: {sign}{txn.Currency} {txn.Amount:F2}  {txn.CounterpartyName}  ({txn.Date}) - {txn.Status.ToUpperInvariant()}

            """;
        }

        result += "╚══════════════════════════════════════════════════════════════════╝";
        return result;
    }

    [Description("Makes a payment from the customer's wallet to a recipient. This action requires customer approval before execution.")]
    public static string MakePayment(
        [Description("The name of the payment recipient")] string recipientName,
        [Description("The payment amount in euros")] decimal amount,
        [Description("A description or reference for the payment")] string description)
    {
        if (string.IsNullOrWhiteSpace(recipientName))
        {
            return "❌ Recipient name is required.";
        }

        if (amount <= 0 || amount > 5000)
        {
            return "❌ Invalid payment amount. Please enter an amount between €0.01 and €5,000.00.";
        }

        var txnId = $"TXN{Random.Shared.Next(10000, 99999)}";
        var wallet = Wallets["DEFAULT"];
        var newBalance = wallet.Balance - amount;
        var timestamp = DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss");

        return $"""
            ╔══════════════════════════════════════════════════════════════════╗
            ║ ✅ PAYMENT CONFIRMED                                             ║
            ╠══════════════════════════════════════════════════════════════════╣
            ║                                                                  ║
            ║   Transaction ID:  {txnId,-44} ║
            ║   Recipient:       {recipientName,-44} ║
            ║   Amount:          €{amount,-43:F2} ║
            ║   Description:     {description,-44} ║
            ║   Status:          Completed{"",-35} ║
            ║   Timestamp:       {timestamp,-44} ║
            ║                                                                  ║
            ║   💰 New balance:  €{newBalance,-43:F2} ║
            ║                                                                  ║
            ╚══════════════════════════════════════════════════════════════════╝
            """;
    }

    [Description("Submits a loan request on behalf of the customer. Returns estimated loan terms and monthly payment.")]
    public static string RequestLoan(
        [Description("The requested loan amount in euros")] decimal amount,
        [Description("The purpose of the loan (e.g., 'home improvement', 'education', 'personal')")] string purpose,
        [Description("The desired repayment term in months (6, 12, 24, or 36)")] int termMonths)
    {
        if (amount < 100 || amount > 50000)
        {
            return "❌ Invalid loan amount. Please request between €100 and €50,000.";
        }

        if (!LoanInterestRates.ContainsKey(termMonths))
        {
            return "❌ Invalid term. Please choose 6, 12, 24, or 36 months.";
        }

        var interestRate = LoanInterestRates[termMonths];
        var totalRepayment = amount * (1 + interestRate / 100);
        var monthlyPayment = totalRepayment / termMonths;
        var loanRef = $"LOAN{Random.Shared.Next(10000, 99999)}";

        return $"""
            ╔══════════════════════════════════════════════════════════════════╗
            ║ 📋 LOAN REQUEST SUBMITTED                                        ║
            ╠══════════════════════════════════════════════════════════════════╣
            ║                                                                  ║
            ║   Loan Reference:   {loanRef,-43} ║
            ║   Amount:           €{amount,-42:F2} ║
            ║   Purpose:          {purpose,-44} ║
            ║   Term:             {termMonths} months{"",-37} ║
            ║   Interest Rate:    {interestRate:F1}% APR{"",-37} ║
            ║   Monthly Payment:  €{monthlyPayment,-42:F2} ║
            ║   Total Repayment:  €{totalRepayment,-42:F2} ║
            ║                                                                  ║
            ║   Status: Under Review (approval within 24 hours)                ║
            ║   Indicative terms only. Final terms subject to credit review.   ║
            ║                                                                  ║
            ╚══════════════════════════════════════════════════════════════════╝
            """;
    }

    // ═══════════════════════════════════════════════════════════════════
    // Internal Data Types
    // ═══════════════════════════════════════════════════════════════════

    private record WalletAccount(
        string Id,
        string OwnerName,
        decimal Balance,
        string Currency,
        string LastUpdated);

    private record TransactionRecord(
        string Id,
        string Type,
        string CounterpartyName,
        decimal Amount,
        string Currency,
        string Description,
        string Date,
        string Status);
}
