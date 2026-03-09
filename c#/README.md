# Microsoft Agent Framework - Getting Started

Welcome to the **VivaWallet Agent Demo**! This tutorial walks you through building a menu-driven CLI application using the Microsoft Agent Framework, step by step.

By the end of this guide, you'll have built **VivaBot** - a complete demo showcasing:
- Basic AI agent with Azure OpenAI
- Multi-turn conversations with memory
- Custom tools with human-in-the-loop approval
- Structured data extraction from natural language
- Conversation persistence
- OpenTelemetry observability

---

## Prerequisites

Before starting, ensure you have:

1. **.NET 9.0 SDK** installed
2. **Azure CLI** installed and logged in (`az login`)
3. **Azure OpenAI** resource with a deployed model (gpt-4o recommended)

### Verify Your Setup

```powershell
# Check .NET version
dotnet --version

# Verify Azure CLI login
az account show
```

---

## Quick Start

### Option A: Run the Final Solution

```powershell
cd temp-solution

# Update launchSettings.json with your Azure OpenAI endpoint
# Then run:
dotnet run
```

### Option B: Build It Yourself (Recommended!)

Use the `temp-starter` folder and follow each step below. By the end, your code will match `temp-solution`.

```powershell
cd temp-starter
code .
```

---

## Step 0: Project Setup

The `temp-starter` folder already has the project configured. Let's verify it works:

```powershell
cd temp-starter
dotnet build
```

### Add Required NuGet Packages

```powershell
# Microsoft Agent Framework
dotnet add package Microsoft.Agents.AI.OpenAI --version 1.0.0-preview.251114.1

# Azure OpenAI SDK
dotnet add package Azure.AI.OpenAI --version 2.3.0-beta.1

# Azure Identity (for AzureCliCredential)
dotnet add package Azure.Identity --version 1.13.2

# OpenTelemetry (for observability - Step 6)
dotnet add package OpenTelemetry --version 1.9.0
dotnet add package OpenTelemetry.Exporter.Console --version 1.9.0
dotnet add package Azure.Monitor.OpenTelemetry.Exporter --version 1.3.0
```
> The starter project has already added those packages, but check just in case!

### Configure Your Azure OpenAI Endpoint

Edit `Properties/launchSettings.json` and set your values:

```json
{
  "profiles": {
    "01-agent-basics": {
      "commandName": "Project",
      "environmentVariables": {
        "AZURE_OPENAI_ENDPOINT": "https://YOUR-RESOURCE.openai.azure.com/",
        "AZURE_OPENAI_DEPLOYMENT_NAME": "gpt-4o",
        "APPLICATIONINSIGHTS_CONNECTION_STRING": ""
      }
    }
  }
}
```

> **Tip**: Run `az login` before running the app - we use `AzureCliCredential` for authentication.

### Run the Starter

```powershell
dotnet run
```

You should see the VivaBot menu. All demos show "NOT YET IMPLEMENTED" - let's fix that!

---

## Step 1: Simple Agent

Let's implement Demo 1 - a basic single-turn agent.

### What You'll Learn

- Create an `AIAgent` with custom instructions (persona)
- Use `AzureOpenAIClient` with `AzureCliCredential` for authentication
- Send messages with `agent.RunAsync(message)`
- Understand that each call is **independent** (no memory)

### Open `Program.cs` and find the `RunSimpleAgentDemo` method

Replace the placeholder implementation with:

```csharp
private static async Task RunSimpleAgentDemo()
{
    ShowDemoHeader(
        "Demo 1: Simple Agent",
        "Basic single-turn interaction with VivaBot.\nEach message is independent - no conversation memory.",
        [
            "Hello! What can you help me with?",
            "What services does VivaWallet offer?",
            "Tell me about payment security"
        ]);

    // Create the agent using AsIChatClient() extension
    AIAgent agent = GetChatClient()
        .CreateAIAgent(
            instructions: VivaBotInstructions,
            name: "VivaBot");

    await RunInteractiveLoop(async (userInput) =>
    {
        // Simple single-turn: no thread, each message is independent
        var response = await agent.RunAsync(userInput);
        return response.Text;
    });
}
```

### Test It

```powershell
dotnet run
```

Select option `[1]` and try these prompts:
- "Hello! What can you help me with?"
- "What services does VivaWallet offer?"

Type `/back` to return to the menu.

### Key Concepts

- `GetChatClient()` creates the Azure OpenAI connection
- `.CreateAIAgent()` wraps it with agent capabilities
- `agent.RunAsync(message)` sends a message and gets a response
- Each call is independent - no memory between messages!

### Try This - See the Limitation!

While still in Demo 1, try this conversation:
1. Say: "My name is Alex"
2. Then ask: "What's my name?"

**Result**: VivaBot won't remember your name! This is because each `RunAsync()` call is independent - there's no conversation memory. Let's fix this in Step 2!

---

## Step 2: Multi-turn Conversation

Now let's add conversation memory using `AgentThread`.

### What You'll Learn

- Use `AgentThread` to maintain conversation history
- Pass the thread to `agent.RunAsync(message, thread)`
- Understand how context is preserved across multiple turns

### Find the `RunMultiTurnDemo` method and replace it:

```csharp
private static async Task RunMultiTurnDemo()
{
    ShowDemoHeader(
        "Demo 2: Multi-turn Conversation",
        "VivaBot remembers your conversation context using AgentThread.\nTry telling it your name, then ask what your name is!",
        [
            "Hi, my name is Alex",
            "What's my name?",
            "I need to pay my electricity bill",
            "What did I say I needed to do?"
        ]);

    // Create the agent
    AIAgent agent = GetChatClient()
        .CreateAIAgent(
            instructions: VivaBotInstructions,
            name: "VivaBot");

    // Create a thread to maintain conversation context
    AgentThread thread = agent.GetNewThread();

    Console.ForegroundColor = ConsoleColor.DarkCyan;
    Console.WriteLine("📝 New conversation thread created. Context will be preserved.\n");
    Console.ResetColor();

    await RunInteractiveLoop(async (userInput) =>
    {
        // Multi-turn: pass the thread to maintain context
        var response = await agent.RunAsync(userInput, thread);
        return response.Text;
    });
}
```

### Test It

Run the app and select `[2]`:
1. Say "Hi, my name is Alex"
2. Then ask "What's my name?"

The agent remembers!

### Key Difference from Step 1

| Step 1 (Simple) | Step 2 (Multi-turn) |
|-----------------|---------------------|
| `agent.RunAsync(message)` | `agent.RunAsync(message, thread)` |
| No memory between calls | Thread preserves context |

### Try This - See the Limitation!

While in Demo 2, try asking:
- "What's my wallet balance?"
- "Pay 50 euros to Maria"

**Result**: VivaBot can talk about payments, but can't actually DO anything! The agent has no access to external functions or data. Let's fix this in Step 3 by adding tools!

---

## Step 3: Function Tools with Approval

Give VivaBot the ability to call wallet functions, with human approval for making payments.

### What You'll Learn

- Use `AIFunctionFactory.Create()` to wrap C# methods as AI tools
- Use `ApprovalRequiredAIFunction` for human-in-the-loop approval
- Handle `response.UserInputRequests` for pending approvals
- Send approval decisions with `approvalRequest.CreateResponse(approved)`

### First, add the required using statement at the top of Program.cs:

```csharp
using System.Text.Json;
```

### Next, implement the tools in `VivaWalletTools.cs`

Open `VivaWalletTools.cs` and replace the stub methods with full implementations. You'll need mock data and four working tools.

Here's the complete implementation:

```csharp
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
            ║   Owner:         {wallet.OwnerName,-46}                          ║
            ║   Wallet ID:     {wallet.Id,-46}                                 ║
            ║   Balance:       {wallet.Currency} {wallet.Balance,-42:F2}       ║
            ║   Last Updated:  {wallet.LastUpdated,-46}                        ║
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
            ║ TRANSACTION HISTORY - Wallet: {customerId,-34}                   ║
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
```

> **Important**: Change the namespace in `VivaWalletTools.cs` from `AgentBasics.Starter` to `AgentBasics` so it matches the final solution, or keep `AgentBasics.Starter` if you prefer - just be consistent.

### Now find the `RunFunctionToolsDemo` method in Program.cs and replace it:

```csharp
private static async Task RunFunctionToolsDemo()
{
    ShowDemoHeader(
        "Demo 3: Function Tools with Approval",
        "VivaBot can call wallet functions. MakePayment requires your approval!\nWatch for the approval prompt when making payments.",
        [
            "What's my wallet balance?",
            "Show me my recent transactions",
            "Pay 120 euros to Athens Electric Co. for electricity bill",
            "I'd like to request a loan of 5000 euros for home improvement over 24 months"
        ]);

    // Create tools - MakePayment requires approval, others don't
    var getBalanceTool = AIFunctionFactory.Create(VivaWalletTools.GetWalletBalance);
    var getTransactionsTool = AIFunctionFactory.Create(VivaWalletTools.GetTransactionHistory);
    var makePaymentTool = new ApprovalRequiredAIFunction(AIFunctionFactory.Create(VivaWalletTools.MakePayment));
    var requestLoanTool = AIFunctionFactory.Create(VivaWalletTools.RequestLoan);

    // Create the agent with tools
    AIAgent agent = GetChatClient()
        .CreateAIAgent(
            instructions: VivaBotInstructions + "\n\nYou have access to wallet tools. Use them to help customers check their balance, view transactions, make payments, and request loans.",
            name: "VivaBot",
            tools: [getBalanceTool, getTransactionsTool, makePaymentTool, requestLoanTool]);

    AgentThread thread = agent.GetNewThread();

    await RunInteractiveLoop(async (userInput) =>
    {
        var response = await agent.RunAsync(userInput, thread);

        // Handle approval requests (human-in-the-loop)
        while (response.UserInputRequests.Any())
        {
            foreach (var request in response.UserInputRequests)
            {
                if (request is FunctionApprovalRequestContent approvalRequest)
                {
                    Console.ForegroundColor = ConsoleColor.Yellow;
                    Console.WriteLine($"\n⚠️  APPROVAL REQUIRED");
                    Console.WriteLine($"   Function: {approvalRequest.FunctionCall.Name}");
                    Console.WriteLine($"   Arguments: {JsonSerializer.Serialize(approvalRequest.FunctionCall.Arguments)}");
                    Console.ResetColor();

                    Console.Write("\n   Approve this action? (y/n): ");
                    var input = Console.ReadLine()?.Trim().ToLowerInvariant();
                    bool approved = input == "y" || input == "yes";

                    Console.ForegroundColor = approved ? ConsoleColor.Green : ConsoleColor.Red;
                    Console.WriteLine(approved ? "   ✅ Approved" : "   ❌ Denied");
                    Console.ResetColor();

                    // Send approval response back to agent
                    var approvalResponse = approvalRequest.CreateResponse(approved);
                    var userMessage = new ChatMessage(ChatRole.User, [approvalResponse]);
                    response = await agent.RunAsync([userMessage], thread);
                }
            }
        }

        return response.Text;
    });
}
```

### Test It

Run the app and select `[3]`:
1. Ask "What's my wallet balance?"
2. Ask "Show me my recent transactions"
3. Say "Pay 120 euros to Athens Electric Co. for electricity bill" - you'll be asked to approve!

### Key Concepts

- `AIFunctionFactory.Create()` wraps a C# method as an AI tool
- `ApprovalRequiredAIFunction` requires human approval before execution
- `response.UserInputRequests` contains pending approval requests
- `approvalRequest.CreateResponse(approved)` sends the decision back

### Try This - See the Limitation!

The agent returns natural language responses. But what if you need **structured data** for your application?

Try: "I need to send 250 euros to Maria for the rent"

**Result**: You get a text response, but not a typed `PaymentRequest` object you can process programmatically! Let's fix this in Step 4 with structured output!

---

## Step 4: Structured Output

Extract typed `PaymentRequest` objects from natural language.

### What You'll Learn

- Use `ChatClientAgent.RunAsync<T>()` for typed responses
- Extract structured data from natural language input
- Cast `AIAgent` to `ChatClientAgent` to access generic methods

### Find the `RunStructuredOutputDemo` method and replace it:

```csharp
private static async Task RunStructuredOutputDemo()
{
    ShowDemoHeader(
        "Demo 4: Structured Output",
        "VivaBot extracts payment request details into a typed PaymentRequest object.\nDescribe a payment naturally and see it parsed into structured data.",
        [
            "I need to send 250 euros to Maria for the rent",
            "Pay Cosmote 32.50 for my phone bill, it's urgent",
            "I want to transfer 1000 EUR to Nikos Georgiou for the car repair we discussed"
        ]);

    var extractionInstructions = """
        You are a payment extraction assistant for VivaWallet.
        Extract payment request details from natural language into structured format.

        Determine the recipient, amount, currency (default EUR if not specified),
        description/purpose, and urgency level (normal, urgent, or scheduled).
        Set confidence based on how clear and complete the payment request is.
        """;

    // Create agent - structured output is handled by RunAsync<T>
    var chatClient = GetChatClient();
    AIAgent agent = chatClient.CreateAIAgent(
        instructions: extractionInstructions,
        name: "PaymentExtractor");

    await RunInteractiveLoop(async (userInput) =>
    {
        // For structured output, we cast to ChatClientAgent to access RunAsync<T>
        if (agent is ChatClientAgent chatClientAgent)
        {
            var response = await chatClientAgent.RunAsync<PaymentRequest>(userInput);

            if (response.Result is not null)
            {
                Console.ForegroundColor = ConsoleColor.Magenta;
                Console.WriteLine("\n📊 Structured Output:");
                Console.ResetColor();
                Console.WriteLine(response.Result.ToString());
                return "Payment request extracted successfully!";
            }
        }

        return "Could not extract payment request from input.";
    });
}
```

### Add the using statement at the top:

```csharp
using AgentBasics.Starter.Models;
```

### Test It

Run the app and select `[4]`:
- "I need to send 250 euros to Maria for the rent"
- "Pay Cosmote 32.50 for my phone bill, it's urgent"

You'll see the structured `PaymentRequest` object with RecipientName, Amount, Currency, and Confidence!

### Try This - See the Limitation!

Go back to Demo 2 (Multi-turn) and have a conversation. Now:
1. Press `/back` to return to menu
2. Select Demo 2 again

**Result**: Your conversation is gone! The agent doesn't remember anything from before. What if you want to save conversations and resume them later? Let's fix this in Step 5!

---

## Step 5: Conversation Persistence

Save and restore conversations across sessions.

### What You'll Learn

- Serialize conversation state with `thread.Serialize()`
- Save thread state to file/database as JSON
- Restore conversations with `agent.DeserializeThread(element)`
- Implement `/save`, `/load`, `/clear` commands

### Add the required using statement at the top of Program.cs:

```csharp
using System.Text.Json;
```

### Add the constant for the file path (near other constants at the top):

```csharp
private const string ConversationFilePath = "conversation_state.json";
```

### Find the `RunPersistenceDemo` method and replace it:

```csharp
private static async Task RunPersistenceDemo()
{
    ShowDemoHeader(
        "Demo 5: Conversation Persistence",
        "Save and restore conversations across sessions.\nCommands: /save, /load, /clear",
        [
            "My name is Jordan and I want to pay my rent",
            "/save",
            "/clear",
            "/load",
            "What's my name and what did I want to do?"
        ]);

    AIAgent agent = GetChatClient()
        .CreateAIAgent(
            instructions: VivaBotInstructions,
            name: "VivaBot");

    AgentThread? thread = agent.GetNewThread();

    Console.ForegroundColor = ConsoleColor.DarkCyan;
    Console.WriteLine("📝 Commands: /save (save conversation), /load (restore), /clear (new conversation)\n");
    Console.ResetColor();

    await RunInteractiveLoop(async (userInput) =>
    {
        // Handle special persistence commands
        switch (userInput.ToLowerInvariant())
        {
            case "/save":
                if (thread is not null)
                {
                    var serialized = thread.Serialize();
                    await File.WriteAllTextAsync(ConversationFilePath, serialized.GetRawText());
                    return "💾 Conversation saved to disk!";
                }
                return "❌ No active conversation to save.";

            case "/load":
                if (File.Exists(ConversationFilePath))
                {
                    var json = await File.ReadAllTextAsync(ConversationFilePath);
                    var element = JsonDocument.Parse(json).RootElement;
                    thread = agent.DeserializeThread(element);
                    return "📂 Conversation restored from disk!";
                }
                return "❌ No saved conversation found.";

            case "/clear":
                thread = agent.GetNewThread();
                return "🆕 Started new conversation thread.";

            default:
                if (thread is null)
                {
                    thread = agent.GetNewThread();
                }
                var response = await agent.RunAsync(userInput, thread);
                return response.Text;
        }
    });
}
```

### Test It

Run the app and select `[5]`:
1. Say "My name is Jordan and I want to pay my rent"
2. Type `/save`
3. Type `/clear`
4. Ask "What's my name?" (it won't know!)
5. Type `/load`
6. Ask "What's my name and what did I want to do?" (it remembers!)

### Try This - See the Limitation!

Your agent is working great! But in production, how do you:
- Debug issues when something goes wrong?
- Monitor performance and latency?
- Track which tools are being called?

**Result**: Without observability, you're flying blind! Let's fix this in Step 6 with OpenTelemetry tracing!

---

## Step 6: Observability

Add OpenTelemetry tracing to monitor agent behavior.

### What You'll Learn

- Create a `TracerProvider` with activity sources
- Use `.AsBuilder().UseOpenTelemetry().Build()` middleware
- Export traces to console with `AddConsoleExporter()`
- Export to Azure Monitor with `AddAzureMonitorTraceExporter()`
- View agent spans, tool calls, and timing information

### Add the using statements at the top:

```csharp
using Azure.Monitor.OpenTelemetry.Exporter;
using OpenTelemetry;
using OpenTelemetry.Trace;
```

### Add the AppInsights config constant (near other config at the top):

```csharp
private static readonly string? AppInsightsConnectionString = Environment.GetEnvironmentVariable("APPLICATIONINSIGHTS_CONNECTION_STRING");
```

### Find the `RunObservabilityDemo` method and replace it:

```csharp
private static async Task RunObservabilityDemo()
{
    ShowDemoHeader(
        "Demo 6: Observability with OpenTelemetry",
        "See traces and spans logged to console (and optionally Azure Monitor).\nWatch the telemetry output as you chat!",
        [
            "Hello VivaBot!",
            "What's my wallet balance?",
            "Show me my recent transactions"
        ]);

    // Create unique source for tracing
    string sourceName = $"VivaBot-{Guid.NewGuid():N}";

    // Setup OpenTelemetry
    var tracerProviderBuilder = Sdk.CreateTracerProviderBuilder()
        .AddSource(sourceName)
        .AddSource("*Microsoft.Agents.AI")
        .AddConsoleExporter();

    if (!string.IsNullOrWhiteSpace(AppInsightsConnectionString))
    {
        tracerProviderBuilder.AddAzureMonitorTraceExporter(options =>
            options.ConnectionString = AppInsightsConnectionString);
        Console.ForegroundColor = ConsoleColor.Green;
        Console.WriteLine("📊 Azure Monitor tracing enabled!\n");
        Console.ResetColor();
    }
    else
    {
        Console.ForegroundColor = ConsoleColor.DarkYellow;
        Console.WriteLine("ℹ️  Console tracing only. Set APPLICATIONINSIGHTS_CONNECTION_STRING for Azure Monitor.\n");
        Console.ResetColor();
    }

    using var tracerProvider = tracerProviderBuilder.Build();

    // Create tools for this demo
    var getBalanceTool = AIFunctionFactory.Create(VivaWalletTools.GetWalletBalance);
    var getTransactionsTool = AIFunctionFactory.Create(VivaWalletTools.GetTransactionHistory);

    // Create agent with OpenTelemetry middleware
    AIAgent agent = GetChatClient()
        .CreateAIAgent(
            instructions: VivaBotInstructions,
            name: "VivaBot",
            tools: [getBalanceTool, getTransactionsTool])
        .AsBuilder()
        .UseOpenTelemetry(sourceName: sourceName)
        .Build();

    AgentThread thread = agent.GetNewThread();

    Console.ForegroundColor = ConsoleColor.Cyan;
    Console.WriteLine("🔍 Telemetry traces will appear below:\n");
    Console.WriteLine("─".PadRight(60, '─'));
    Console.ResetColor();

    await RunInteractiveLoop(async (userInput) =>
    {
        var response = await agent.RunAsync(userInput, thread);
        Console.WriteLine("─".PadRight(60, '─'));
        return response.Text;
    });
}
```

### Test It

Run the app and select `[6]`:
- Say "Hello VivaBot!"
- Ask "What's my wallet balance?"

You'll see OpenTelemetry traces in the console with span information!

---

## Congratulations!

You've built a complete agent demo with:

- **Demo 1**: Simple single-turn agent
- **Demo 2**: Multi-turn with AgentThread memory
- **Demo 3**: Function tools with human-in-the-loop approval
- **Demo 4**: Structured output extraction
- **Demo 5**: Conversation persistence
- **Demo 6**: OpenTelemetry observability

Your `temp-starter` folder should now match `temp-solution`!

---

## Sample Prompts Reference

### Demo 1 - Simple Agent
- "Hello! What can you help me with?"
- "What services does VivaWallet offer?"

### Demo 2 - Multi-turn
- "My name is Alex" then "What's my name?"

### Demo 3 - Function Tools
- "What's my wallet balance?"
- "Show me my recent transactions"
- "Pay 120 euros to Athens Electric Co. for electricity bill"
- "Request a loan of 5000 euros for 24 months"

### Demo 4 - Structured Output
- "I need to send 250 euros to Maria for the rent"
- "Pay Cosmote 32.50 for my phone bill, it's urgent"

### Demo 5 - Persistence
- `/save`, `/load`, `/clear`

### Demo 6 - Observability
- "What's my wallet balance?" (watch the traces!)

---

## Resources

- [Microsoft Agent Framework GitHub](https://github.com/microsoft/agent-framework)
- [Azure OpenAI Documentation](https://learn.microsoft.com/azure/ai-services/openai/)
- [OpenTelemetry .NET](https://opentelemetry.io/docs/languages/net/)

---

## Disclaimer

This demo is for educational purposes only. The wallet and payment functionality is simulated. No real financial transactions are performed.
