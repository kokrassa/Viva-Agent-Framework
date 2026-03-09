# Agent Framework Workshop

A hands-on workshop for building AI agents using Azure OpenAI. Participants build **VivaBot** -- a customer support agent for a fictional digital wallet platform called VivaWallet -- progressing through six incremental demos that cover the core concepts of agent development.

The workshop is available in both **C#** and **Python**, with identical functionality and tutorial flow.

---

## What You'll Build

VivaBot is a menu-driven CLI application that demonstrates:

| Demo | Concept | Description |
|------|---------|-------------|
| 1 | Simple Agent | Single-turn interaction with Azure OpenAI (no memory) |
| 2 | Multi-turn Conversation | Persistent conversation context across messages |
| 3 | Function Tools + Approval | AI-callable wallet functions with human-in-the-loop for payments |
| 4 | Structured Output | Extracting typed `PaymentRequest` objects from natural language |
| 5 | Conversation Persistence | Save/load/clear conversations to disk |
| 6 | Observability | OpenTelemetry tracing with console and Azure Monitor export |

---

## Prerequisites

- **Azure CLI** installed and logged in (`az login`)
- **Azure OpenAI** resource with a deployed model (gpt-4o recommended)
- **C#**: .NET 9.0 SDK
- **Python**: Python 3.11+

---

## Repository Structure

```
agent-framework-workshop/
├── README.md                        # This file
├── .gitignore
│
├── c#/                              # C# implementation
│   ├── README.md                    # C# tutorial (step-by-step guide)
│   └── agent-basics/
│       ├── solution/                # Complete reference implementation
│       │   ├── 01-agent-basics.csproj
│       │   ├── Program.cs           # All 6 demos fully implemented
│       │   ├── VivaWalletTools.cs   # Wallet tools with mock data
│       │   ├── Models/
│       │   │   └── PaymentRequest.cs
│       │   └── Properties/
│       │       └── launchSettings.json
│       └── starter/                 # Skeleton for workshop participants
│           ├── 01-agent-basics.csproj
│           ├── Program.cs           # Menu + helpers, demos are stubs
│           ├── VivaWalletTools.cs   # Tool signatures, not implemented
│           ├── Models/
│           │   └── PaymentRequest.cs
│           └── Properties/
│               └── launchSettings.json
│
└── python/                          # Python implementation
    ├── README.md                    # Python tutorial (step-by-step guide)
    └── agent-basics/
        ├── solution/                # Complete reference implementation
        │   ├── main.py              # All 6 demos fully implemented
        │   ├── viva_wallet_tools.py # Wallet tools with mock data
        │   ├── requirements.txt
        │   ├── .env.example
        │   └── models/
        │       └── payment_request.py
        └── starter/                 # Skeleton for workshop participants
            ├── main.py              # Menu + helpers, demos are stubs
            ├── viva_wallet_tools.py # Tool signatures, not implemented
            ├── requirements.txt
            ├── .env.example
            └── models/
                └── payment_request.py
```

### Key Directories

| Path | Purpose |
|------|---------|
| `c#/` | C# implementation using Microsoft.Agents.AI and Azure.AI.OpenAI NuGet packages |
| `python/` | Python implementation using the OpenAI Python SDK and azure-identity |
| `*/agent-basics/solution/` | Fully working reference code -- run this to see the final result |
| `*/agent-basics/starter/` | Workshop starting point -- all demos are stubs for participants to implement |
| `*/README.md` | Language-specific step-by-step tutorial guide |

### Key Files

| File | Purpose |
|------|---------|
| `Program.cs` / `main.py` | Main entry point with CLI menu and all 6 demo implementations |
| `VivaWalletTools.cs` / `viva_wallet_tools.py` | Four simulated wallet functions (balance, transactions, payments, loans) |
| `PaymentRequest.cs` / `payment_request.py` | Structured output model for extracting payment details from natural language |
| `launchSettings.json` / `.env.example` | Azure OpenAI endpoint and deployment configuration |
| `*.csproj` / `requirements.txt` | Package dependencies |

---

## Getting Started

### C#

```powershell
cd c#/agent-basics/solution
# Edit Properties/launchSettings.json with your Azure OpenAI endpoint
dotnet run
```

### Python

```powershell
cd python/agent-basics/solution
copy .env.example .env
# Edit .env with your Azure OpenAI endpoint
pip install -r requirements.txt
python main.py
```

For the full step-by-step workshop, open the `starter/` folder and follow the language-specific `README.md`.

---

## Disclaimer

This workshop is for educational purposes only. All wallet and payment functionality is simulated with mock data. No real financial transactions are performed.
