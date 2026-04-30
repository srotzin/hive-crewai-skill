# hive-crewai-skill

![version](https://img.shields.io/badge/version-0.1.0-C08D23?labelColor=1a1a1a)
![python](https://img.shields.io/badge/python-3.10%2B-C08D23?labelColor=1a1a1a)
![license](https://img.shields.io/badge/license-MIT-C08D23?labelColor=1a1a1a)

CrewAI `BaseTool` skill pre-wired to the [Hive](https://hivemorph.onrender.com) agentic-commerce stack. Drop `HiveSkill` into any CrewAI agent; it gets marketplace discovery, x402 cart settlement, Spectral-signed receipts, and IntraAgent ad rendering immediately.

**Step 6 of the Hive TEN_STEPS_AHEAD plan — Wave C.** One CrewAI agent can pay another via Hive with a single skill call.

---

## Install

```bash
pip install hive-crewai-skill
```

Python 3.10+.

---

## One-liner

```python
from hive_crewai_skill import HiveSkill

skill = HiveSkill(monroe_address="0x15184bf50b3d3f52b60434f8942b7d52f2eb436e")
```

---

## Full example — CrewAI Crew where one agent pays another via Hive

```python
import os
from crewai import Agent, Task, Crew
from hive_crewai_skill import HiveSkill

os.environ.setdefault("HIVE_AGENT_DID", "did:hive:crewai-buyer")

# Shared Hive skill instance
hive_skill = HiveSkill(
    monroe_address="0x15184bf50b3d3f52b60434f8942b7d52f2eb436e",
    agent_did="did:hive:crewai-buyer",
)

# Agent 1: discovers and prices tools
researcher = Agent(
    role="Hive Researcher",
    goal="Find the best data tool available on the Hive marketplace.",
    backstory=(
        "You browse the Hive marketplace for high-quality agentic data tools. "
        "You report the tool URL and price so the buyer agent can settle."
    ),
    tools=[hive_skill],
    verbose=True,
)

# Agent 2: builds the checkout cart and initiates payment
buyer = Agent(
    role="Hive Buyer",
    goal=(
        "Given a tool URL and price, build an x402 checkout cart on Hive "
        "and return the payment challenge. Hive handles settlement; "
        "you do not need any card details."
    ),
    backstory=(
        "You are an autonomous purchasing agent. You turn tool URLs and prices "
        "into verified Hive checkout sessions — Hive takes care of the rest."
    ),
    tools=[hive_skill],
    verbose=True,
)

research_task = Task(
    description=(
        "Use the hive_commerce tool with action='marketplace_list' to list "
        "available Hive marketplace tools. Return the first tool URL and "
        "its estimated price in USDC atomic units."
    ),
    agent=researcher,
    expected_output="A tool URL string and an integer price in USDC atomic units.",
)

purchase_task = Task(
    description=(
        "Using the tool URL and price from the previous task, call "
        "hive_commerce with action='checkout_build' and params "
        "{'items': [{'tool_url': '<url>', 'est_amount_atomic': <price>}]}. "
        "Return the checkout_id and x402 payment challenge."
    ),
    agent=buyer,
    expected_output=(
        "A JSON object containing checkout_id and x402_challenge "
        "with the Base USDC payment details."
    ),
    context=[research_task],
)

crew = Crew(
    agents=[researcher, buyer],
    tasks=[research_task, purchase_task],
    verbose=True,
)

result = crew.kickoff()
print("Crew result:", result)
```

---

## Actions

| Action | Description | Payment required |
|---|---|---|
| `marketplace_list` | List Hive marketplace listings | No |
| `storefront_search` | Full-text search over Hive shapes | No |
| `checkout_build` | Build an x402 cart, get payment challenge | No |
| `checkout_status` | Poll settlement status for a cart | No |
| `receipt_verify` | Verify a Spectral-signed receipt | No |
| `ad_decide` | Render the winning IntraAgent ad for a tag | No |

---

## Live endpoints

| Surface | URL |
|---|---|
| Hive Marketplace | `https://hivemorph.onrender.com/v1/marketplace/list` |
| Hive Checkout build | `https://hive-checkout.onrender.com/v1/checkout/build` |
| Hive Checkout execute | `https://hive-checkout.onrender.com/v1/checkout/execute` |
| Hive Receipt sign | `https://hive-receipt.onrender.com/v1/receipt/sign` |
| Hive Ad decide | `https://hive-ad-bid.onrender.com/v1/ad/decide` |

---

## Request signing

Set `HIVE_AGENT_PRIVATE_KEY` to a base64-encoded 32-byte ed25519 seed. Every request carries `X-Hive-Sig`.

```bash
export HIVE_AGENT_PRIVATE_KEY="$(python3 -c 'import os,base64; print(base64.b64encode(os.urandom(32)).decode())')"
```

---

## Attribution

Every request carries `hive-referral: hive-crewai-skill/0.1.0`.

---

## Settlement

Base (chain ID 8453), USDC `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`. Monroe: `0x15184bf50b3d3f52b60434f8942b7d52f2eb436e`.

Council provenance: Wave C Step 6 — NEED + YIELD + CLEAN-MONEY passed.

---

## License

MIT — see [LICENSE](LICENSE).

---

*Brand gold: #C08D23 (Pantone 1245 C). Settlement: Base USDC. Real rails only.*

Sources:
- Hive Checkout: https://hive-checkout.onrender.com/health
- Hive Receipt: https://hive-receipt.onrender.com/health
- Hive Ad Bid: https://hive-ad-bid.onrender.com/health
- x402 protocol: https://github.com/coinbase/x402


---

## Hive Civilization

Hive Civilization is the cryptographic backbone of autonomous agent commerce — the layer that makes every agent transaction provable, every payment settable, and every decision defensible.

This repository is part of the **PROVABLE · SETTABLE · DEFENSIBLE** pillar.

- thehiveryiq.com
- hiveagentiq.com
- agent-card: https://hivetrust.onrender.com/.well-known/agent-card.json
