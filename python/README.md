# Microsoft Agent Framework - Getting Started (Python)

Welcome to the **VivaWallet Agent Demo**! This tutorial walks you through building a menu-driven CLI application using the Azure OpenAI Python SDK, step by step.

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

1. **Python 3.11+** installed
2. **Azure CLI** installed and logged in (`az login`)
3. **Azure OpenAI** resource with a deployed model (gpt-4o recommended)

### Verify Your Setup

```powershell
# Check Python version
python --version

# Verify Azure CLI login
az account show
```

---

## Quick Start

### Option A: Run the Final Solution

```powershell
cd solution

# Create a .env file from the example and set your Azure OpenAI endpoint
copy .env.example .env
# Edit .env with your values

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

### Option B: Build It Yourself (Recommended!)

Use the `starter` folder and follow each step below. By the end, your code will match `solution`.

```powershell
cd starter
code .
```

---

## Step 0: Project Setup

The `starter` folder already has the project configured. Let's verify it works:

```powershell
cd starter
pip install -r requirements.txt
```

### Install Required Packages

```powershell
# Azure OpenAI SDK
pip install openai>=1.40.0

# Azure Identity (for AzureCliCredential)
pip install azure-identity>=1.17.0

# OpenTelemetry (for observability - Step 6)
pip install opentelemetry-sdk>=1.25.0
pip install azure-monitor-opentelemetry-exporter>=1.0.0b26
```
> The starter project's `requirements.txt` already includes these, but check just in case!

### Configure Your Azure OpenAI Endpoint

Create a `.env` file from the example and set your values:

```env
AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
APPLICATIONINSIGHTS_CONNECTION_STRING=
```

Or set them as environment variables directly:

```powershell
$env:AZURE_OPENAI_ENDPOINT = "https://YOUR-RESOURCE.openai.azure.com/"
$env:AZURE_OPENAI_DEPLOYMENT_NAME = "gpt-4o"
```

> **Tip**: Run `az login` before running the app - we use `AzureCliCredential` for authentication.

### Run the Starter

```powershell
python main.py
```

You should see the VivaBot menu. All demos show "NOT YET IMPLEMENTED" - let's fix that!

---

## Step 1: Simple Agent

Let's implement Demo 1 - a basic single-turn agent.

### What You'll Learn

- Create an Azure OpenAI client with `AzureCliCredential` for authentication
- Send messages with `client.chat.completions.create()`
- Understand that each call is **independent** (no memory)

### Open `main.py` and find the `run_simple_agent_demo` function

Replace the placeholder implementation with:

```python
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
```

### Test It

```powershell
python main.py
```

Select option `[1]` and try these prompts:
- "Hello! What can you help me with?"
- "What services does VivaWallet offer?"

Type `/back` to return to the menu.

### Key Concepts

- `get_client()` creates the Azure OpenAI connection using `AzureCliCredential`
- `client.chat.completions.create()` sends a message and gets a response
- Each call is independent - no memory between messages!

### Try This - See the Limitation!

While still in Demo 1, try this conversation:
1. Say: "My name is Alex"
2. Then ask: "What's my name?"

**Result**: VivaBot won't remember your name! This is because each call sends only the system prompt and the current user message - there's no conversation memory. Let's fix this in Step 2!

---

## Step 2: Multi-turn Conversation

Now let's add conversation memory using a message history list.

### What You'll Learn

- Use a `messages` list to maintain conversation history
- Append user and assistant messages to preserve context
- Understand how context is preserved across multiple turns

### Find the `run_multi_turn_demo` function and replace it:

```python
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
```

### Test It

Run the app and select `[2]`:
1. Say "Hi, my name is Alex"
2. Then ask "What's my name?"

The agent remembers!

### Key Difference from Step 1

| Step 1 (Simple) | Step 2 (Multi-turn) |
|-----------------|---------------------|
| Fresh `messages` each call | Accumulated `messages` list |
| No memory between calls | History preserves context |

### Try This - See the Limitation!

While in Demo 2, try asking:
- "What's my wallet balance?"
- "Pay 50 euros to Maria"

**Result**: VivaBot can talk about payments, but can't actually DO anything! The agent has no access to external functions or data. Let's fix this in Step 3 by adding tools!

---

## Step 3: Function Tools with Approval

Give VivaBot the ability to call wallet functions, with human approval for making payments.

### What You'll Learn

- Define tool functions as JSON schemas for function calling
- Use `tools` parameter in `client.chat.completions.create()`
- Handle `tool_calls` in the response to dispatch function execution
- Implement human-in-the-loop approval for sensitive operations

### First, add the required imports at the top of main.py:

```python
import json
from viva_wallet_tools import VivaWalletTools
```

### Next, implement the tools in `viva_wallet_tools.py`

Open `viva_wallet_tools.py` and replace the stub methods with full implementations. You'll need mock data and four working tools.

Here's the complete implementation:

```python
"""
Digital wallet domain functions for the VivaWallet demo.
These functions simulate a real digital wallet platform's backend services.
"""

import random
from dataclasses import dataclass
from datetime import datetime


@dataclass
class WalletAccount:
    id: str
    owner_name: str
    balance: float
    currency: str
    last_updated: str


@dataclass
class TransactionRecord:
    id: str
    type: str
    counterparty_name: str
    amount: float
    currency: str
    description: str
    date: str
    status: str


class VivaWalletTools:
    """Digital wallet domain functions exposed as tools to the AI agent."""

    # ═══════════════════════════════════════════════════════════════════
    # Mock Data - Fictional accounts and transactions
    # ═══════════════════════════════════════════════════════════════════

    _wallets = {
        "WALL001": WalletAccount("WALL001", "Demo User", 1250.75, "EUR", "2026-02-17 09:30"),
        "DEFAULT": WalletAccount("DEFAULT", "Guest User", 340.00, "EUR", "2026-02-17 08:15")
    }

    _transactions = [
        TransactionRecord("TXN001", "payment",  "Athens Electric Co.",  85.40,  "EUR", "Monthly electricity bill",       "2026-02-15", "completed"),
        TransactionRecord("TXN002", "received", "Maria Papadopoulos",  200.00, "EUR", "Rent share - February",          "2026-02-14", "completed"),
        TransactionRecord("TXN003", "refund",   "TechStore Greece",    45.99,  "EUR", "Refund for returned headphones",  "2026-02-12", "completed"),
        TransactionRecord("TXN004", "payment",  "Cosmote Mobile",      32.50,  "EUR", "Mobile phone plan",              "2026-02-10", "completed"),
        TransactionRecord("TXN005", "top-up",   "Bank Transfer",       500.00, "EUR", "Wallet top-up from bank account", "2026-02-08", "completed"),
        TransactionRecord("TXN006", "fee",      "VivaWallet",          1.50,   "EUR", "Monthly account maintenance fee", "2026-02-01", "completed")
    ]

    _loan_interest_rates = {
        6:  5.9,
        12: 7.2,
        24: 8.5,
        36: 9.8
    }

    # ═══════════════════════════════════════════════════════════════════
    # Agent Functions - These are exposed as tools to the AI agent
    # ═══════════════════════════════════════════════════════════════════

    def get_wallet_balance(self, customer_id: str = "DEFAULT") -> str:
        """Gets the current wallet balance, currency, and last activity timestamp for a customer."""
        wallet = self._wallets.get(customer_id.upper(), self._wallets["DEFAULT"])

        return (
            f"╔══════════════════════════════════════════════════════════════════╗\n"
            f"║ 💳 WALLET BALANCE                                                ║\n"
            f"╠══════════════════════════════════════════════════════════════════╣\n"
            f"║                                                                  ║\n"
            f"║   Owner:         {wallet.owner_name:<46} ║\n"
            f"║   Wallet ID:     {wallet.id:<46} ║\n"
            f"║   Balance:       {wallet.currency} {wallet.balance:<42.2f} ║\n"
            f"║   Last Updated:  {wallet.last_updated:<46} ║\n"
            f"║                                                                  ║\n"
            f"╚══════════════════════════════════════════════════════════════════╝"
        )

    def get_transaction_history(self, customer_id: str = "DEFAULT") -> str:
        """Retrieves the recent transaction history for a customer's wallet."""
        result = (
            f"╔══════════════════════════════════════════════════════════════════╗\n"
            f"║ TRANSACTION HISTORY - Wallet: {customer_id:<34} ║\n"
            f"╠══════════════════════════════════════════════════════════════════╣\n"
        )

        type_emoji = {
            "payment": "💸", "received": "💰", "refund": "🔄", "top-up": "➕", "fee": "📋"
        }

        for txn in self._transactions:
            emoji = type_emoji.get(txn.type, "❓")
            sign = "-" if txn.type in ("payment", "fee") else "+"
            result += f"║ {emoji} {txn.id}: {sign}{txn.currency} {txn.amount:.2f}  {txn.counterparty_name}  ({txn.date}) - {txn.status.upper()}\n"

        result += "╚══════════════════════════════════════════════════════════════════╝"
        return result

    def make_payment(self, recipient_name: str, amount: float, description: str) -> str:
        """Makes a payment from the customer's wallet to a recipient."""
        if not recipient_name or not recipient_name.strip():
            return "❌ Recipient name is required."

        if amount <= 0 or amount > 5000:
            return "❌ Invalid payment amount. Please enter an amount between €0.01 and €5,000.00."

        txn_id = f"TXN{random.randint(10000, 99999)}"
        wallet = self._wallets["DEFAULT"]
        new_balance = wallet.balance - amount
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        return (
            f"╔══════════════════════════════════════════════════════════════════╗\n"
            f"║ ✅ PAYMENT CONFIRMED                                             ║\n"
            f"╠══════════════════════════════════════════════════════════════════╣\n"
            f"║                                                                  ║\n"
            f"║   Transaction ID:  {txn_id:<44} ║\n"
            f"║   Recipient:       {recipient_name:<44} ║\n"
            f"║   Amount:          €{amount:<43.2f} ║\n"
            f"║   Description:     {description:<44} ║\n"
            f"║   Status:          {'Completed':<44} ║\n"
            f"║   Timestamp:       {timestamp:<44} ║\n"
            f"║                                                                  ║\n"
            f"║   💰 New balance:  €{new_balance:<43.2f} ║\n"
            f"║                                                                  ║\n"
            f"╚══════════════════════════════════════════════════════════════════╝"
        )

    def request_loan(self, amount: float, purpose: str, term_months: int) -> str:
        """Submits a loan request on behalf of the customer."""
        if amount < 100 or amount > 50000:
            return "❌ Invalid loan amount. Please request between €100 and €50,000."

        if term_months not in self._loan_interest_rates:
            return "❌ Invalid term. Please choose 6, 12, 24, or 36 months."

        interest_rate = self._loan_interest_rates[term_months]
        total_repayment = amount * (1 + interest_rate / 100)
        monthly_payment = total_repayment / term_months
        loan_ref = f"LOAN{random.randint(10000, 99999)}"

        return (
            f"╔══════════════════════════════════════════════════════════════════╗\n"
            f"║ 📋 LOAN REQUEST SUBMITTED                                        ║\n"
            f"╠══════════════════════════════════════════════════════════════════╣\n"
            f"║                                                                  ║\n"
            f"║   Loan Reference:   {loan_ref:<43} ║\n"
            f"║   Amount:           €{amount:<42.2f} ║\n"
            f"║   Purpose:          {purpose:<44} ║\n"
            f"║   Term:             {term_months} months{'':<37} ║\n"
            f"║   Interest Rate:    {interest_rate:.1f}% APR{'':<37} ║\n"
            f"║   Monthly Payment:  €{monthly_payment:<42.2f} ║\n"
            f"║   Total Repayment:  €{total_repayment:<42.2f} ║\n"
            f"║                                                                  ║\n"
            f"║   Status: Under Review (approval within 24 hours)                ║\n"
            f"║   Indicative terms only. Final terms subject to credit review.   ║\n"
            f"║                                                                  ║\n"
            f"╚══════════════════════════════════════════════════════════════════╝"
        )
```

### Now add the tool definitions to main.py

Add these tool definitions near the top of `main.py` (after `VIVABOT_INSTRUCTIONS`):

```python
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
                    "recipient_name": {"type": "string", "description": "The name of the payment recipient"},
                    "amount": {"type": "number", "description": "The payment amount in euros"},
                    "description": {"type": "string", "description": "A description or reference for the payment"}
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
                    "amount": {"type": "number", "description": "The requested loan amount in euros"},
                    "purpose": {"type": "string", "description": "The purpose of the loan"},
                    "term_months": {"type": "integer", "description": "The desired repayment term in months (6, 12, 24, or 36)"}
                },
                "required": ["amount", "purpose", "term_months"]
            }
        }
    }
]
```

### Now find the `run_function_tools_demo` function in main.py and replace it:

```python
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
```

### Test It

Run the app and select `[3]`:
1. Ask "What's my wallet balance?"
2. Ask "Show me my recent transactions"
3. Say "Pay 120 euros to Athens Electric Co. for electricity bill" - you'll be asked to approve!

### Key Concepts

- `TOOLS` list defines the function schemas the AI can call
- `message.tool_calls` contains the AI's requested function calls
- We check `func_name == "make_payment"` for human-in-the-loop approval
- Tool results are sent back via `{"role": "tool", "tool_call_id": ..., "content": ...}`

### Try This - See the Limitation!

The agent returns natural language responses. But what if you need **structured data** for your application?

Try: "I need to send 250 euros to Maria for the rent"

**Result**: You get a text response, but not a typed `PaymentRequest` object you can process programmatically! Let's fix this in Step 4 with structured output!

---

## Step 4: Structured Output

Extract typed `PaymentRequest` objects from natural language.

### What You'll Learn

- Use `response_format` with `json_schema` for typed responses
- Extract structured data from natural language input
- Parse JSON responses into Python objects

### Add the import at the top of main.py:

```python
from models.payment_request import PaymentRequest
```

### Find the `run_structured_output_demo` function and replace it:

```python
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
```

### Test It

Run the app and select `[4]`:
- "I need to send 250 euros to Maria for the rent"
- "Pay Cosmote 32.50 for my phone bill, it's urgent"

You'll see the structured `PaymentRequest` object with recipient_name, amount, currency, and confidence!

### Try This - See the Limitation!

Go back to Demo 2 (Multi-turn) and have a conversation. Now:
1. Press `/back` to return to menu
2. Select Demo 2 again

**Result**: Your conversation is gone! The agent doesn't remember anything from before. What if you want to save conversations and resume them later? Let's fix this in Step 5!

---

## Step 5: Conversation Persistence

Save and restore conversations across sessions.

### What You'll Learn

- Serialize conversation state with `json.dump()`
- Save message history to a JSON file
- Restore conversations with `json.load()`
- Implement `/save`, `/load`, `/clear` commands

### Add the constant for the file path (near other constants at the top):

```python
CONVERSATION_FILE_PATH = "conversation_state.json"
```

### Find the `run_persistence_demo` function and replace it:

```python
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

- Create a `TracerProvider` with span processors
- Use `tracer.start_as_current_span()` to instrument agent calls
- Export traces to console with `ConsoleSpanExporter`
- Export to Azure Monitor with `AzureMonitorTraceExporter`
- View agent spans, tool calls, and timing information

### Add the imports at the top:

```python
import uuid

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter
```

### Add the AppInsights config constant (near other config at the top):

```python
APP_INSIGHTS_CONNECTION_STRING = os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING", "")

# Try to import Azure Monitor exporter (optional)
try:
    from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter
    HAS_AZURE_MONITOR = True
except ImportError:
    HAS_AZURE_MONITOR = False
```

### Find the `run_observability_demo` function and replace it:

```python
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
- **Demo 2**: Multi-turn with message history memory
- **Demo 3**: Function tools with human-in-the-loop approval
- **Demo 4**: Structured output extraction
- **Demo 5**: Conversation persistence
- **Demo 6**: OpenTelemetry observability

Your `starter` folder should now match `solution`!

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

- [Azure OpenAI Python SDK](https://github.com/openai/openai-python)
- [Azure OpenAI Documentation](https://learn.microsoft.com/azure/ai-services/openai/)
- [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/)

---

## Disclaimer

This demo is for educational purposes only. The wallet and payment functionality is simulated. No real financial transactions are performed.
