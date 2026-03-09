# ═══════════════════════════════════════════════════════════════════════════
# Microsoft Agent Framework - Getting Started (Python)
# ═══════════════════════════════════════════════════════════════════════════
#
# VivaBot - VivaWallet Agent Demo
# Follow README.md step-by-step to implement each demo!
#
# Before starting:
#   1. Create a .env file with your Azure OpenAI endpoint (see .env.example)
#   2. Run `az login` to authenticate with Azure CLI
#
# ═══════════════════════════════════════════════════════════════════════════

import asyncio
import os
import sys

from azure.identity import AzureCliCredential
from openai import AzureOpenAI


# ═══════════════════════════════════════════════════════════════════════════
# Configuration
# ═══════════════════════════════════════════════════════════════════════════

ENDPOINT = os.environ.get("AZURE_OPENAI_ENDPOINT")
if not ENDPOINT:
    raise RuntimeError("AZURE_OPENAI_ENDPOINT environment variable is not set. Check your .env file.")

DEPLOYMENT_NAME = os.environ.get("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")

VIVABOT_INSTRUCTIONS = """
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
""".strip()


# ═══════════════════════════════════════════════════════════════════════════
# Helper: Create Azure OpenAI client
# ═══════════════════════════════════════════════════════════════════════════

def get_client() -> AzureOpenAI:
    credential = AzureCliCredential()
    token = credential.get_token("https://cognitiveservices.azure.com/.default")
    return AzureOpenAI(
        azure_endpoint=ENDPOINT,
        api_key=token.token,
        api_version="2024-12-01-preview"
    )


# ═══════════════════════════════════════════════════════════════════════════
# Menu & Helper Methods
# ═══════════════════════════════════════════════════════════════════════════

def show_main_menu():
    print("\033[96m", end="")  # Cyan
    print("""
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
    """)
    print("\033[0m", end="")  # Reset
    print("Select an option: ", end="", flush=True)


def show_demo_header(title: str, description: str, prompt_suggestions: list[str]):
    os.system("cls" if os.name == "nt" else "clear")
    print(f"\033[92m", end="")  # Green
    print(f"\n═══════════════════════════════════════════════════════════════════")
    print(f"  {title}")
    print(f"═══════════════════════════════════════════════════════════════════")
    print("\033[0m", end="")  # Reset

    print(f"\n{description}\n")

    print("\033[93m", end="")  # Yellow
    print("💡 Try these prompts:")
    for prompt in prompt_suggestions:
        print(f"   • {prompt}")
    print("\033[0m", end="")  # Reset

    print("\033[90m", end="")  # Dark gray
    print("\n   Type '/back' to return to main menu\n")
    print("\033[0m", end="")  # Reset


async def run_interactive_loop(process_input):
    while True:
        print("\033[97m", end="")  # White
        user_input = input("\n🧑 You: ").strip()
        print("\033[0m", end="")  # Reset

        if not user_input:
            continue

        if user_input.lower() == "/back":
            os.system("cls" if os.name == "nt" else "clear")
            return

        try:
            print("\033[90m⏳ Processing...\033[0m")

            response = await process_input(user_input)

            print("\033[96m", end="")  # Cyan
            print("\n🤖 VivaBot: ", end="")
            print("\033[0m", end="")  # Reset
            print(response)
        except Exception as ex:
            print(f"\033[91m\n❌ Error: {ex}\033[0m")


# ═══════════════════════════════════════════════════════════════════════════
# Demo 1: Simple Agent
# TODO: Implement following README.md Step 1
# ═══════════════════════════════════════════════════════════════════════════

async def run_simple_agent_demo():
    print("\n🚧 Demo 1: NOT YET IMPLEMENTED")
    print("   Follow README.md Step 1 to implement this demo.\n")
    input("Press Enter to return to menu...")
    os.system("cls" if os.name == "nt" else "clear")


# ═══════════════════════════════════════════════════════════════════════════
# Demo 2: Multi-turn Conversation
# TODO: Implement following README.md Step 2
# ═══════════════════════════════════════════════════════════════════════════

async def run_multi_turn_demo():
    print("\n🚧 Demo 2: NOT YET IMPLEMENTED")
    print("   Follow README.md Step 2 to implement this demo.\n")
    input("Press Enter to return to menu...")
    os.system("cls" if os.name == "nt" else "clear")


# ═══════════════════════════════════════════════════════════════════════════
# Demo 3: Function Tools with Approval
# TODO: Implement following README.md Step 3
# ═══════════════════════════════════════════════════════════════════════════

async def run_function_tools_demo():
    print("\n🚧 Demo 3: NOT YET IMPLEMENTED")
    print("   Follow README.md Step 3 to implement this demo.\n")
    input("Press Enter to return to menu...")
    os.system("cls" if os.name == "nt" else "clear")


# ═══════════════════════════════════════════════════════════════════════════
# Demo 4: Structured Output
# TODO: Implement following README.md Step 4
# ═══════════════════════════════════════════════════════════════════════════

async def run_structured_output_demo():
    print("\n🚧 Demo 4: NOT YET IMPLEMENTED")
    print("   Follow README.md Step 4 to implement this demo.\n")
    input("Press Enter to return to menu...")
    os.system("cls" if os.name == "nt" else "clear")


# ═══════════════════════════════════════════════════════════════════════════
# Demo 5: Conversation Persistence
# TODO: Implement following README.md Step 5
# ═══════════════════════════════════════════════════════════════════════════

async def run_persistence_demo():
    print("\n🚧 Demo 5: NOT YET IMPLEMENTED")
    print("   Follow README.md Step 5 to implement this demo.\n")
    input("Press Enter to return to menu...")
    os.system("cls" if os.name == "nt" else "clear")


# ═══════════════════════════════════════════════════════════════════════════
# Demo 6: Observability
# TODO: Implement following README.md Step 6
# ═══════════════════════════════════════════════════════════════════════════

async def run_observability_demo():
    print("\n🚧 Demo 6: NOT YET IMPLEMENTED")
    print("   Follow README.md Step 6 to implement this demo.\n")
    input("Press Enter to return to menu...")
    os.system("cls" if os.name == "nt" else "clear")


# ═══════════════════════════════════════════════════════════════════════════
# Main Entry Point
# ═══════════════════════════════════════════════════════════════════════════

async def main():
    sys.stdout.reconfigure(encoding="utf-8")

    while True:
        show_main_menu()
        choice = input().strip()

        try:
            if choice == "1":
                await run_simple_agent_demo()
            elif choice == "2":
                await run_multi_turn_demo()
            elif choice == "3":
                await run_function_tools_demo()
            elif choice == "4":
                await run_structured_output_demo()
            elif choice == "5":
                await run_persistence_demo()
            elif choice == "6":
                await run_observability_demo()
            elif choice == "0":
                print("\n👋 Thanks for using VivaBot! Your wallet, your way. Goodbye!\n")
                return
            else:
                print("\n⚠️  Invalid option. Please try again.\n")
        except Exception as ex:
            print(f"\033[91m\n❌ Error: {ex}\n\033[0m")


if __name__ == "__main__":
    asyncio.run(main())
