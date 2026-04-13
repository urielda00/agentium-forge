# 🛠️ Agentium-Forge

**Agentium-Forge** is an industrial-grade AI Multi-Agent System designed for autonomous and controlled software development. Built on **LangGraph**, it implements an isolated agent architecture that enables planning, execution, and code testing within a secure environment (Staging).

## 🚀 Overview
The project strictly separates the "Forge" (**Zone A**) from the "Target Product" (**Zone B**). Agents operate within Zone A to generate code, but the code is written and executed in an isolated draft directory until final approval by the human manager.

## 🏗️ System Architecture
The system operates as a cyclical State Graph:

1.  **Tech Lead (The Architect):** Analyzes the manager's request and breaks it down into a structured JSON Execution Plan.
2.  **Manager Gate (Human-in-the-Loop):** The system pauses and presents the plan to the manager for approval or feedback.
3.  **Controller (The Orchestrator):** Routes tasks to the relevant agents and manages the QA loop.
4.  **Specialized Workers:**
    * **Backend:** Develops logic and APIs in Node.js/Python.
    * **Frontend:** Builds user interfaces with React and Tailwind.
    * **DevOps:** Manages infrastructure, Docker configurations, and scripts.
5.  **QA Agent (The Gatekeeper):** Performs static analysis and code execution in Staging. Approves or rejects tasks.
6.  **Reporter:** Summarizes the changes and executes the "Deployment" from Staging to Production.

## ✨ Key Features
* **Safe Execution Loop:** An iterative self-testing loop that runs until a valid result is achieved.
* **Context Isolation:** Each agent receives only the information necessary for its specific sub-task, preventing AI "hallucinations" and optimizing token usage.
* **Sudo Mode:** A secure mechanism allowing the manager to input a password to execute destructive actions or direct production deletions, bypassing the standard staging flow.
* **Smart Deletions:** The ability to recursively scan the target project and safely stage files and subdirectories for deletion with manager approval.

## 🛠️ Tech Stack
* **Language:** Python 3.10+
* **Framework:** LangGraph, LangChain
* **AI Model:** OpenAI GPT-4o-mini / GPT-4o
* **Database:** SQLite (State persistence & Logging)
* **Environment:** Docker & Docker-Compose

## 📁 Project Structure
```text
agentium-forge/
├── main.py              # Entry point & CLI
├── config.py            # Global settings & LLM init
├── core/
│   ├── state.py         # ForgeState definition
│   └── graph.py         # LangGraph workflow logic
├── nodes/               # Agent node implementations
│   ├── tech_lead.py
│   ├── manager.py
│   ├── controller.py
│   └── ...
├── tools/               # File ops, execution, & sudo tools
├── agents/              # System prompts & registries
└── utils/               # DB management & staging logic