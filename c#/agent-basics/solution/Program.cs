using System.Text.Json;
using Azure.AI.OpenAI;
using Azure.Identity;
using Azure.Monitor.OpenTelemetry.Exporter;
using Microsoft.Agents.AI;
using Microsoft.Agents.AI.OpenAI;
using Microsoft.Extensions.AI;
using OpenTelemetry;
using OpenTelemetry.Trace;
using AgentBasics.Models;

namespace AgentBasics;

/// <summary>
/// VivaBot - VivaWallet Agent Demo
/// A menu-driven CLI demonstrating Microsoft Agent Framework capabilities.
/// </summary>
public class Program
{
    // ═══════════════════════════════════════════════════════════════════
    // Configuration
    // ═══════════════════════════════════════════════════════════════════

    private static readonly string Endpoint = Environment.GetEnvironmentVariable("AZURE_OPENAI_ENDPOINT")
        ?? throw new InvalidOperationException("AZURE_OPENAI_ENDPOINT environment variable is not set. Check launchSettings.json");

    private static readonly string DeploymentName = Environment.GetEnvironmentVariable("AZURE_OPENAI_DEPLOYMENT_NAME")
        ?? "gpt-4o";

    private static readonly string? AppInsightsConnectionString = Environment.GetEnvironmentVariable("APPLICATIONINSIGHTS_CONNECTION_STRING");

    private const string VivaBotInstructions = """
        You are VivaBot, a friendly and knowledgeable customer support agent for VivaWallet.

        You help customers with:
        - Checking their wallet balance and account status
        - Viewing recent transactions and payment history
        - Making payments and transfers to other people or businesses
        - Requesting personal loans with transparent terms

        Always be helpful, professional, and prioritize the security of customer funds.
        When discussing payments, confirm details before proceeding.
        When discussing loans, clearly explain the terms and interest rates.
        Keep responses concise but friendly.

        The customer's default wallet ID is DEFAULT.
        """;

    private const string ConversationFilePath = "conversation_state.json";

    // ═══════════════════════════════════════════════════════════════════
    // Main Entry Point
    // ═══════════════════════════════════════════════════════════════════

    public static async Task Main(string[] args)
    {
        Console.OutputEncoding = System.Text.Encoding.UTF8;

        while (true)
        {
            ShowMainMenu();
            var choice = Console.ReadLine()?.Trim();

            try
            {
                switch (choice)
                {
                    case "1":
                        await RunSimpleAgentDemo();
                        break;
                    case "2":
                        await RunMultiTurnDemo();
                        break;
                    case "3":
                        await RunFunctionToolsDemo();
                        break;
                    case "4":
                        await RunStructuredOutputDemo();
                        break;
                    case "5":
                        await RunPersistenceDemo();
                        break;
                    case "6":
                        await RunObservabilityDemo();
                        break;
                    case "0":
                        Console.WriteLine("\n👋 Thanks for using VivaBot! Your wallet, your way. Goodbye!\n");
                        return;
                    default:
                        Console.WriteLine("\n⚠️  Invalid option. Please try again.\n");
                        break;
                }
            }
            catch (Exception ex)
            {
                Console.ForegroundColor = ConsoleColor.Red;
                Console.WriteLine($"\n❌ Error: {ex.Message}\n");
                Console.ResetColor();
            }
        }
    }

    // ═══════════════════════════════════════════════════════════════════
    // Menu Display
    // ═══════════════════════════════════════════════════════════════════

    private static void ShowMainMenu()
    {
        Console.ForegroundColor = ConsoleColor.Cyan;
        Console.WriteLine("""

        ╔════════════════════════════════════════════════════════════════╗
        ║         💳 VivaBot - VivaWallet Agent Demo 💳                 ║
        ╠════════════════════════════════════════════════════════════════╣
        ║                                                                ║
        ║   [1] Simple Agent          - Basic chat interaction           ║
        ║   [2] Multi-turn            - Conversation with memory         ║
        ║   [3] Function Tools        - Wallet tools + approval          ║
        ║   [4] Structured Output     - Extract payment requests         ║
        ║   [5] Persistence           - Save/restore conversations       ║
        ║   [6] Observability         - OpenTelemetry tracing            ║
        ║                                                                ║
        ║   [0] Exit                                                     ║
        ║                                                                ║
        ╚════════════════════════════════════════════════════════════════╝

        """);
        Console.ResetColor();
        Console.Write("Select an option: ");
    }

    private static void ShowDemoHeader(string title, string description, string[] promptSuggestions)
    {
        Console.Clear();
        Console.ForegroundColor = ConsoleColor.Green;
        Console.WriteLine($"\n═══════════════════════════════════════════════════════════════════");
        Console.WriteLine($"  {title}");
        Console.WriteLine($"═══════════════════════════════════════════════════════════════════");
        Console.ResetColor();

        Console.WriteLine($"\n{description}\n");

        Console.ForegroundColor = ConsoleColor.Yellow;
        Console.WriteLine("💡 Try these prompts:");
        foreach (var prompt in promptSuggestions)
        {
            Console.WriteLine($"   • {prompt}");
        }
        Console.ResetColor();

        Console.ForegroundColor = ConsoleColor.DarkGray;
        Console.WriteLine("\n   Type '/back' to return to main menu\n");
        Console.ResetColor();
    }

    // ═══════════════════════════════════════════════════════════════════
    // Helper: Create base chat client
    // ═══════════════════════════════════════════════════════════════════

    private static IChatClient GetChatClient()
    {
        return new AzureOpenAIClient(new Uri(Endpoint), new AzureCliCredential())
            .GetChatClient(DeploymentName)
            .AsIChatClient();
    }

    // ═══════════════════════════════════════════════════════════════════
    // Demo 1: Simple Agent
    // ═══════════════════════════════════════════════════════════════════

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

    // ═══════════════════════════════════════════════════════════════════
    // Demo 2: Multi-turn Conversation
    // ═══════════════════════════════════════════════════════════════════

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

    // ═══════════════════════════════════════════════════════════════════
    // Demo 3: Function Tools with Approval
    // ═══════════════════════════════════════════════════════════════════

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

    // ═══════════════════════════════════════════════════════════════════
    // Demo 4: Structured Output
    // ═══════════════════════════════════════════════════════════════════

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

    // ═══════════════════════════════════════════════════════════════════
    // Demo 5: Conversation Persistence
    // ═══════════════════════════════════════════════════════════════════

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

    // ═══════════════════════════════════════════════════════════════════
    // Demo 6: Observability
    // ═══════════════════════════════════════════════════════════════════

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

    // ═══════════════════════════════════════════════════════════════════
    // Interactive Loop Helper
    // ═══════════════════════════════════════════════════════════════════

    private static async Task RunInteractiveLoop(Func<string, Task<string?>> processInput)
    {
        while (true)
        {
            Console.ForegroundColor = ConsoleColor.White;
            Console.Write("\n🧑 You: ");
            Console.ResetColor();

            var userInput = Console.ReadLine()?.Trim();

            if (string.IsNullOrWhiteSpace(userInput))
            {
                continue;
            }

            if (userInput.Equals("/back", StringComparison.OrdinalIgnoreCase))
            {
                Console.Clear();
                return;
            }

            try
            {
                Console.ForegroundColor = ConsoleColor.DarkGray;
                Console.WriteLine("⏳ Processing...");
                Console.ResetColor();

                var response = await processInput(userInput);

                Console.ForegroundColor = ConsoleColor.Cyan;
                Console.Write("\n🤖 VivaBot: ");
                Console.ResetColor();
                Console.WriteLine(response);
            }
            catch (Exception ex)
            {
                Console.ForegroundColor = ConsoleColor.Red;
                Console.WriteLine($"\n❌ Error: {ex.Message}");
                Console.ResetColor();
            }
        }
    }
}
