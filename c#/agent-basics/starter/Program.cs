// ═══════════════════════════════════════════════════════════════════════════
// Microsoft Agent Framework - Getting Started
// ═══════════════════════════════════════════════════════════════════════════
//
// VivaBot - VivaWallet Agent Demo
// Follow README.md step-by-step to implement each demo!
//
// Before starting:
//   1. Update Properties/launchSettings.json with your Azure OpenAI endpoint
//   2. Run `az login` to authenticate with Azure CLI
//
// ═══════════════════════════════════════════════════════════════════════════

using Azure.AI.OpenAI;
using Azure.Identity;
using Microsoft.Agents.AI;
using Microsoft.Agents.AI.OpenAI;
using Microsoft.Extensions.AI;

namespace AgentBasics.Starter;

public class Program
{
    // ═══════════════════════════════════════════════════════════════════
    // Configuration
    // ═══════════════════════════════════════════════════════════════════

    private static readonly string Endpoint = Environment.GetEnvironmentVariable("AZURE_OPENAI_ENDPOINT")
        ?? throw new InvalidOperationException("AZURE_OPENAI_ENDPOINT environment variable is not set. Check launchSettings.json");

    private static readonly string DeploymentName = Environment.GetEnvironmentVariable("AZURE_OPENAI_DEPLOYMENT_NAME")
        ?? "gpt-4o";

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
    // Menu & Helper Methods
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

    private static IChatClient GetChatClient()
    {
        return new AzureOpenAIClient(new Uri(Endpoint), new AzureCliCredential())
            .GetChatClient(DeploymentName)
            .AsIChatClient();
    }

    private static async Task RunInteractiveLoop(Func<string, Task<string?>> processInput)
    {
        while (true)
        {
            Console.ForegroundColor = ConsoleColor.White;
            Console.Write("\n🧑 You: ");
            Console.ResetColor();

            var userInput = Console.ReadLine()?.Trim();

            if (string.IsNullOrWhiteSpace(userInput))
                continue;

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

    // ═══════════════════════════════════════════════════════════════════
    // Demo 1: Simple Agent
    // TODO: Implement following README.md Step 1
    // ═══════════════════════════════════════════════════════════════════

    private static async Task RunSimpleAgentDemo()
    {
        Console.WriteLine("\n🚧 Demo 1: NOT YET IMPLEMENTED");
        Console.WriteLine("   Follow README.md Step 1 to implement this demo.\n");
        Console.WriteLine("Press any key to return to menu...");
        Console.ReadKey();
        Console.Clear();
        await Task.CompletedTask;
    }

    // ═══════════════════════════════════════════════════════════════════
    // Demo 2: Multi-turn Conversation
    // TODO: Implement following README.md Step 2
    // ═══════════════════════════════════════════════════════════════════

    private static async Task RunMultiTurnDemo()
    {
        Console.WriteLine("\n🚧 Demo 2: NOT YET IMPLEMENTED");
        Console.WriteLine("   Follow README.md Step 2 to implement this demo.\n");
        Console.WriteLine("Press any key to return to menu...");
        Console.ReadKey();
        Console.Clear();
        await Task.CompletedTask;
    }

    // ═══════════════════════════════════════════════════════════════════
    // Demo 3: Function Tools with Approval
    // TODO: Implement following README.md Step 3
    // ═══════════════════════════════════════════════════════════════════

    private static async Task RunFunctionToolsDemo()
    {
        Console.WriteLine("\n🚧 Demo 3: NOT YET IMPLEMENTED");
        Console.WriteLine("   Follow README.md Step 3 to implement this demo.\n");
        Console.WriteLine("Press any key to return to menu...");
        Console.ReadKey();
        Console.Clear();
        await Task.CompletedTask;
    }

    // ═══════════════════════════════════════════════════════════════════
    // Demo 4: Structured Output
    // TODO: Implement following README.md Step 4
    // ═══════════════════════════════════════════════════════════════════

    private static async Task RunStructuredOutputDemo()
    {
        Console.WriteLine("\n🚧 Demo 4: NOT YET IMPLEMENTED");
        Console.WriteLine("   Follow README.md Step 4 to implement this demo.\n");
        Console.WriteLine("Press any key to return to menu...");
        Console.ReadKey();
        Console.Clear();
        await Task.CompletedTask;
    }

    // ═══════════════════════════════════════════════════════════════════
    // Demo 5: Conversation Persistence
    // TODO: Implement following README.md Step 5
    // ═══════════════════════════════════════════════════════════════════

    private static async Task RunPersistenceDemo()
    {
        Console.WriteLine("\n🚧 Demo 5: NOT YET IMPLEMENTED");
        Console.WriteLine("   Follow README.md Step 5 to implement this demo.\n");
        Console.WriteLine("Press any key to return to menu...");
        Console.ReadKey();
        Console.Clear();
        await Task.CompletedTask;
    }

    // ═══════════════════════════════════════════════════════════════════
    // Demo 6: Observability
    // TODO: Implement following README.md Step 6
    // ═══════════════════════════════════════════════════════════════════

    private static async Task RunObservabilityDemo()
    {
        Console.WriteLine("\n🚧 Demo 6: NOT YET IMPLEMENTED");
        Console.WriteLine("   Follow README.md Step 6 to implement this demo.\n");
        Console.WriteLine("Press any key to return to menu...");
        Console.ReadKey();
        Console.Clear();
        await Task.CompletedTask;
    }
}
