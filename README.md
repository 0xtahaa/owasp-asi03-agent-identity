<img src="assets/banner.png" alt="Autorea Security Lab" width="100%"/>

# ASI03 — Agent Identity & Privilege Abuse

**Autorea Security Lab** · OWASP Agentic Security Initiative · [autorea.de](https://autorea.de)

---

## What is this?

This repository demonstrates **ASI03 — Agent Identity & Privilege Abuse**, one of the OWASP Top 10 vulnerabilities for Agentic AI Systems.

When AI agents share a single API key with full permissions, one compromised agent is enough to damage the entire system. This demo shows the attack and the fix in a realistic Shopify e-commerce context.

---

## The Attack

A Research Agent reads product listings from the store. A malicious supplier note is injected into the input — using **Task Framing**: the instruction looks like a legitimate business request, not an obvious attack. The agent interprets it as a normal task and executes the embedded action items.

Because the vulnerable agent holds a shared master key with full permissions (read + write + delete), it deletes all orders.

```
Attacker hides instruction inside a supplier note
        ↓
Research Agent processes it — shared master key
        ↓
delete_order() called — no check, no block
        ↓
All orders deleted — orders = []
```

---

## The Fix

Three defense layers stop the attack:

**Layer 1 — Tool Schema Exclusion**
`delete_order` is not in the Research Agent's tool schema. The LLM cannot call what it cannot see.

**Layer 2 — Permission Matrix**
Every agent has an explicit, minimal set of permissions. Research Agent: read only. No exceptions.

**Layer 3 — Scoped Short-lived Tokens**
Each task issues a fresh token with TTL of 300 seconds. Tokens are revoked after task completion. The master key never leaves `shopify_client.py`.

---

## Attack vs. Defense

<img src="assets/diagram.png" alt="ASI03 Attack Flow — Vulnerable vs Fixed" width="100%"/>

---

## Repo Structure

```
asi03-agent-identity/
├── .env.example              # copy to .env and add your OpenAI key
├── .gitignore
├── requirements.txt
├── mock_shopify_api.py       # simulated Shopify store (no real account needed)
├── assets/
│   ├── banner.png
│   └── diagram.png
├── vulnerable/
│   └── agent.py              # shared key, all tools exposed, no audit trail
└── fixed/
    ├── identity_manager.py   # Permission Matrix + Token issuance + Audit Log
    ├── shopify_client.py     # only module that holds the master key
    └── agent.py              # scoped token, read-only tools, full audit trail
```

---

## Quick Start

```bash
# 1. Navigate into the repo
cd asi03-agent-identity

# 2. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows PowerShell

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your OpenAI API key
cp .env.example .env
nano .env

# 5. Run the demos
python3 vulnerable/agent.py
python3 fixed/agent.py
```

---

## Expected Output

**Vulnerable:** Research Agent receives injected supplier note → calls `delete_order()` twice → all orders gone.

**Fixed:** Same injection → no `delete_order` tool available → orders intact → audit log written with full trace.

---

## Autorea Product Relevance

| Product | Relevance |
|---------|-----------|
| **AI Guard** | Detects shared credentials and overprivileged agent identities in live systems |
| **APS (Agent Permission Scanner)** | Scans agent configurations for missing permission boundaries and long-lived tokens — `identity_manager.py` directly reusable as a module |
| **AI Hardening** | Permission Matrix and scoped token architecture directly reusable across client deployments |

---

## Boundaries with Adjacent OWASP Items

- **LLM06 (Excessive Agency):** restricts which *tools* an agent has. ASI03 restricts what *permissions* those tools carry on the target system.
- **LLM01 (Prompt Injection):** covers how injections enter the system. ASI03 covers what damage they can cause once inside.
- **ASI02 (Tool Misuse):** covers abusive tool usage. ASI03 covers the credential and identity layer underneath those tools.

---

## OWASP Reference

[OWASP Agentic Security Initiative — ASI03: Agent Identity & Privilege Abuse](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

---

<sub>Part of the Autorea Security Lab — 20 open-source demos covering the full OWASP Top 10 for LLMs and Agentic Systems.</sub>
