# ═══════════════════════════════════════════════════════════════════════════
# Microsoft Agent Framework - Getting Started (Python)
# ═══════════════════════════════════════════════════════════════════════════
#
# VivaBot - VivaWallet Agent Demo
# A menu-driven CLI demonstrating Microsoft Agent Framework capabilities.
#
# Before starting:
#   1. Create a .env file with your Azure OpenAI endpoint (see .env.example)
#   2. Run `az login` to authenticate with Azure CLI
#
# ═══════════════════════════════════════════════════════════════════════════

import asyncio
import json
import os
import sys
import uuid

from azure.identity import AzureCliCredential
from openai import AzureOpenAI
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter

from viva_wallet_tools import VivaWalletTools
from models.payment_request import PaymentRequest

# Try to import Azure Monitor exporter (optional)
try:
    from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter
    HAS_AZURE_MONITOR = True
except ImportError:
    HAS_AZURE_MONITOR = False


# ═══════════════════════════════════════════════════════════════════════════
# Configuration
# ═══════════════════════════════════════════════════════════════════════════

ENDPOINT = os.environ.get("AZURE_OPENAI_ENDPOINT")
if not ENDPOINT:
    raise RuntimeError("AZURE_OPENAI_ENDPOINT environment variable is not set. Check your .env file.")

DEPLOYMENT_NAME = os.environ.get("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
APP_INSIGHTS_CONNECTION_STRING = os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING", "")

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

CONVERSATION_FILE_PATH = "conversation_state.json"

# Tool definitions for function calling
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_wallet_balance",
            "description": "Gets the current wallet balance, currency, and last activity timestamp for a customer",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "The customer/wallet ID (use 'DEFAULT' for demo)"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_transaction_history",
            "description": "Retrieves the recent transaction history for a customer's wallet, showing payments, receipts, refunds, and fees",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "The customer/wallet ID (use 'DEFAULT' for demo)"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "make_payment",
            "description": "Makes a payment from the customer's wallet to a recipient. This action requires customer approval before execution.",
            "parameters": {
                "type": "object",
                "properties": {
                    "recipient_name": {
                        "type": "string",
                        "description": "The name of the payment recipient"
                    },
                    "amount": {
                        "type": "number",
                        "description": "The payment amount in euros"
                    },
                    "description": {
                        "type": "string",
                        "description": "A description or reference for the payment"
                    }
                },
                "required": ["recipient_name", "amount", "description"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "request_loan",
            "description": "Submits a loan request on behalf of the customer. Returns estimated loan terms and monthly payment.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "number",
                        "description": "The requested loan amount in euros"
                    },
                    "purpose": {
                        "type": "string",
                        "description": "The purpose of the loan (e.g., 'home improvement', 'education', 'personal')"
                    },
                    "term_months": {
                        "type": "integer",
                        "description": "The desired repayment term in months (6, 12, 24, or 36)"
                    }
                },
                "required": ["amount", "purpose", "term_months"]
            }
        }
    }
]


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
# Menu Display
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


# ═══════════════════════════════════════════════════════════════════════════
# Interactive Loop Helper
# ═══════════════════════════════════════════════════════════════════════════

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
# ═══════════════════════════════════════════════════════════════════════════

async def run_simple_agent_demo():
    show_demo_header(
        "Demo 1: Simple Agent",
        "Basic single-turn interaction with VivaBot.\nEach message is independent - no conversation memory.",
        [
            "Hello! What can you help me with?",
            "What services does VivaWallet offer?",
            "Tell me about payment security"
        ])

    client = get_client()

    async def process(user_input: str) -> str:
        # Simple single-turn: no history, each message is independent
        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": VIVABOT_INSTRUCTIONS},
                {"role": "user", "content": user_input}
            ]
        )
        return response.choices[0].message.content or ""

    await run_interactive_loop(process)


# ═══════════════════════════════════════════════════════════════════════════
# Demo 2: Multi-turn Conversation
# ═══════════════════════════════════════════════════════════════════════════

async def run_multi_turn_demo():
    show_demo_header(
        "Demo 2: Multi-turn Conversation",
        "VivaBot remembers your conversation context using message history.\nTry telling it your name, then ask what your name is!",
        [
            "Hi, my name is Alex",
            "What's my name?",
            "I need to pay my electricity bill",
            "What did I say I needed to do?"
        ])

    client = get_client()

    # Conversation history acts as the "thread"
    messages = [{"role": "system", "content": VIVABOT_INSTRUCTIONS}]

    print("\033[36m📝 New conversation thread created. Context will be preserved.\n\033[0m")

    async def process(user_input: str) -> str:
        # Multi-turn: append to message history to maintain context
        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=messages
        )

        assistant_message = response.choices[0].message.content or ""
        messages.append({"role": "assistant", "content": assistant_message})
        return assistant_message

    await run_interactive_loop(process)


# ═══════════════════════════════════════════════════════════════════════════
# Demo 3: Function Tools with Approval
# ═══════════════════════════════════════════════════════════════════════════

async def run_function_tools_demo():
    show_demo_header(
        "Demo 3: Function Tools with Approval",
        "VivaBot can call wallet functions. MakePayment requires your approval!\nWatch for the approval prompt when making payments.",
        [
            "What's my wallet balance?",
            "Show me my recent transactions",
            "Pay 120 euros to Athens Electric Co. for electricity bill",
            "I'd like to request a loan of 5000 euros for home improvement over 24 months"
        ])

    client = get_client()
    tools_instance = VivaWalletTools()

    messages = [
        {"role": "system", "content": VIVABOT_INSTRUCTIONS + "\n\nYou have access to wallet tools. Use them to help customers check their balance, view transactions, make payments, and request loans."}
    ]

    def dispatch_tool(name: str, arguments: dict) -> str:
        if name == "get_wallet_balance":
            return tools_instance.get_wallet_balance(arguments.get("customer_id", "DEFAULT"))
        elif name == "get_transaction_history":
            return tools_instance.get_transaction_history(arguments.get("customer_id", "DEFAULT"))
        elif name == "make_payment":
            return tools_instance.make_payment(
                arguments["recipient_name"],
                float(arguments["amount"]),
                arguments["description"]
            )
        elif name == "request_loan":
            return tools_instance.request_loan(
                float(arguments["amount"]),
                arguments["purpose"],
                int(arguments["term_months"])
            )
        return "Unknown tool"

    async def process(user_input: str) -> str:
        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=messages,
            tools=TOOLS
        )

        message = response.choices[0].message

        # Handle tool calls in a loop (agent may call multiple tools or chain calls)
        while message.tool_calls:
            messages.append(message)

            for tool_call in message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)

                # Human-in-the-loop approval for make_payment
                if func_name == "make_payment":
                    print(f"\033[93m\n⚠️  APPROVAL REQUIRED\033[0m")
                    print(f"   Function: {func_name}")
                    print(f"   Arguments: {json.dumps(func_args)}")

                    approval = input("\n   Approve this action? (y/n): ").strip().lower()
                    approved = approval in ("y", "yes")

                    if approved:
                        print("\033[92m   ✅ Approved\033[0m")
                        result = dispatch_tool(func_name, func_args)
                    else:
                        print("\033[91m   ❌ Denied\033[0m")
                        result = "Payment was denied by the customer."
                else:
                    result = dispatch_tool(func_name, func_args)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

            # Get next response after tool results
            response = client.chat.completions.create(
                model=DEPLOYMENT_NAME,
                messages=messages,
                tools=TOOLS
            )
            message = response.choices[0].message

        assistant_content = message.content or ""
        messages.append({"role": "assistant", "content": assistant_content})
        return assistant_content

    await run_interactive_loop(process)


# ═══════════════════════════════════════════════════════════════════════════
# Demo 4: Structured Output
# ═══════════════════════════════════════════════════════════════════════════

async def run_structured_output_demo():
    show_demo_header(
        "Demo 4: Structured Output",
        "VivaBot extracts payment request details into a typed PaymentRequest object.\nDescribe a payment naturally and see it parsed into structured data.",
        [
            "I need to send 250 euros to Maria for the rent",
            "Pay Cosmote 32.50 for my phone bill, it's urgent",
            "I want to transfer 1000 EUR to Nikos Georgiou for the car repair we discussed"
        ])

    extraction_instructions = """
You are a payment extraction assistant for VivaWallet.
Extract payment request details from natural language into structured format.

Determine the recipient, amount, currency (default EUR if not specified),
description/purpose, and urgency level (normal, urgent, or scheduled).
Set confidence based on how clear and complete the payment request is.
""".strip()

    client = get_client()

    async def process(user_input: str) -> str:
        response = client.chat.completions.create(
            model=DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": extraction_instructions},
                {"role": "user", "content": user_input}
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "PaymentRequest",
                    "strict": True,
                    "schema": PaymentRequest.json_schema()
                }
            }
        )

        content = response.choices[0].message.content or ""

        try:
            data = json.loads(content)
            payment = PaymentRequest.from_dict(data)

            print(f"\033[95m\n📊 Structured Output:\033[0m")
            print(str(payment))
            return "Payment request extracted successfully!"
        except (json.JSONDecodeError, KeyError):
            return "Could not extract payment request from input."

    await run_interactive_loop(process)


# ═══════════════════════════════════════════════════════════════════════════
# Demo 5: Conversation Persistence
# ═══════════════════════════════════════════════════════════════════════════

async def run_persistence_demo():
    show_demo_header(
        "Demo 5: Conversation Persistence",
        "Save and restore conversations across sessions.\nCommands: /save, /load, /clear",
        [
            "My name is Jordan and I want to pay my rent",
            "/save",
            "/clear",
            "/load",
            "What's my name and what did I want to do?"
        ])

    client = get_client()
    messages = [{"role": "system", "content": VIVABOT_INSTRUCTIONS}]

    print("\033[36m📝 Commands: /save (save conversation), /load (restore), /clear (new conversation)\n\033[0m")

    async def process(user_input: str) -> str:
        nonlocal messages

        # Handle special persistence commands
        command = user_input.lower()

        if command == "/save":
            if len(messages) > 1:
                with open(CONVERSATION_FILE_PATH, "w", encoding="utf-8") as f:
                    json.dump(messages, f, indent=2, ensure_ascii=False)
                return "💾 Conversation saved to disk!"
            return "❌ No active conversation to save."

        elif command == "/load":
            if os.path.exists(CONVERSATION_FILE_PATH):
                with open(CONVERSATION_FILE_PATH, "r", encoding="utf-8") as f:
                    messages = json.load(f)
                return "📂 Conversation restored from disk!"
            return "❌ No saved conversation found."

        elif command == "/clear":
            messages = [{"role": "system", "content": VIVABOT_INSTRUCTIONS}]
            return "🆕 Started new conversation thread."

        else:
            messages.append({"role": "user", "content": user_input})

            response = client.chat.completions.create(
                model=DEPLOYMENT_NAME,
                messages=messages
            )

            assistant_message = response.choices[0].message.content or ""
            messages.append({"role": "assistant", "content": assistant_message})
            return assistant_message

    await run_interactive_loop(process)


# ═══════════════════════════════════════════════════════════════════════════
# Demo 6: Observability
# ═══════════════════════════════════════════════════════════════════════════

async def run_observability_demo():
    show_demo_header(
        "Demo 6: Observability with OpenTelemetry",
        "See traces and spans logged to console (and optionally Azure Monitor).\nWatch the telemetry output as you chat!",
        [
            "Hello VivaBot!",
            "What's my wallet balance?",
            "Show me my recent transactions"
        ])

    # Create unique source for tracing
    source_name = f"VivaBot-{uuid.uuid4().hex}"

    # Setup OpenTelemetry
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))

    if APP_INSIGHTS_CONNECTION_STRING and HAS_AZURE_MONITOR:
        exporter = AzureMonitorTraceExporter(connection_string=APP_INSIGHTS_CONNECTION_STRING)
        provider.add_span_processor(SimpleSpanProcessor(exporter))
        print("\033[92m📊 Azure Monitor tracing enabled!\n\033[0m")
    else:
        print("\033[33mℹ️  Console tracing only. Set APPLICATIONINSIGHTS_CONNECTION_STRING for Azure Monitor.\n\033[0m")

    trace.set_tracer_provider(provider)
    tracer = trace.get_tracer(source_name)

    client = get_client()
    tools_instance = VivaWalletTools()

    messages = [{"role": "system", "content": VIVABOT_INSTRUCTIONS + "\n\nYou have access to wallet tools. Use them to help customers check their balance and view transactions."}]

    tools_subset = [TOOLS[0], TOOLS[1]]  # Only balance and transactions for this demo

    def dispatch_tool(name: str, arguments: dict) -> str:
        if name == "get_wallet_balance":
            return tools_instance.get_wallet_balance(arguments.get("customer_id", "DEFAULT"))
        elif name == "get_transaction_history":
            return tools_instance.get_transaction_history(arguments.get("customer_id", "DEFAULT"))
        return "Unknown tool"

    async def process(user_input: str) -> str:
        with tracer.start_as_current_span("agent_run") as span:
            span.set_attribute("user.input", user_input)

            messages.append({"role": "user", "content": user_input})

            with tracer.start_as_current_span("openai_chat_completion"):
                response = client.chat.completions.create(
                    model=DEPLOYMENT_NAME,
                    messages=messages,
                    tools=tools_subset
                )

            message = response.choices[0].message

            while message.tool_calls:
                messages.append(message)

                for tool_call in message.tool_calls:
                    func_name = tool_call.function.name
                    func_args = json.loads(tool_call.function.arguments)

                    with tracer.start_as_current_span(f"tool_call.{func_name}") as tool_span:
                        tool_span.set_attribute("tool.name", func_name)
                        tool_span.set_attribute("tool.arguments", json.dumps(func_args))
                        result = dispatch_tool(func_name, func_args)
                        tool_span.set_attribute("tool.result_length", len(result))

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })

                with tracer.start_as_current_span("openai_chat_completion"):
                    response = client.chat.completions.create(
                        model=DEPLOYMENT_NAME,
                        messages=messages,
                        tools=tools_subset
                    )
                message = response.choices[0].message

            assistant_content = message.content or ""
            messages.append({"role": "assistant", "content": assistant_content})

            span.set_attribute("agent.response_length", len(assistant_content))

            print("─" * 60)
            return assistant_content

    print("\033[96m🔍 Telemetry traces will appear below:\n\033[0m")
    print("─" * 60)

    await run_interactive_loop(process)

    # Shutdown the tracer provider
    provider.shutdown()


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
