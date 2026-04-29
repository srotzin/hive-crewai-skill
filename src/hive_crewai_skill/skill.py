"""
HiveSkill — CrewAI BaseTool subclass wired to Hive.

Usage::

    from crewai import Agent, Task, Crew
    from hive_crewai_skill import HiveSkill

    hive_skill = HiveSkill(
        monroe_address="0x15184bf50b3d3f52b60434f8942b7d52f2eb436e"
    )

    buyer_agent = Agent(
        role="Hive Buyer",
        goal="Purchase data tools from the Hive marketplace",
        tools=[hive_skill],
        verbose=True,
    )

    task = Task(
        description="Search the Hive marketplace for yield optimization tools "
                    "and build a checkout cart for the first result.",
        agent=buyer_agent,
        expected_output="A JSON checkout cart with x402 payment challenge.",
    )

    crew = Crew(agents=[buyer_agent], tasks=[task], verbose=True)
    result = crew.kickoff()
    print(result)
"""

from __future__ import annotations

import json
import os
from typing import Any, Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from hive_crewai_skill.client import HiveClient


# ── Input schema ─────────────────────────────────────────────────────────────

class HiveSkillInput(BaseModel):
    """Input for HiveSkill."""

    action: str = Field(
        description=(
            "The Hive action to perform. One of: "
            "'marketplace_list', 'storefront_search', "
            "'checkout_build', 'checkout_status', "
            "'receipt_verify', 'ad_decide'."
        )
    )
    params: Optional[dict[str, Any]] = Field(
        default=None,
        description=(
            "Action-specific parameters as a JSON-serializable dict. "
            "For 'storefront_search': {'query': 'settlement'}. "
            "For 'checkout_build': {'items': [{'tool_url': '...', "
            "'est_amount_atomic': 1000}], 'buyer_did': '...'}. "
            "For 'checkout_status': {'checkout_id': '...'}. "
            "For 'receipt_verify': {'receipt_id': '...'}. "
            "For 'ad_decide': {'publisher_did': '...', 'tag': '...', 'context': '...'}."
        ),
    )


# ── HiveSkill ─────────────────────────────────────────────────────────────────

class HiveSkill(BaseTool):
    """
    CrewAI skill that gives any agent direct access to the Hive
    agentic-commerce stack: marketplace discovery, x402 cart settlement,
    Spectral-signed receipts, and IntraAgent ad rendering.

    When one CrewAI agent in a Crew calls this skill with action='checkout_build',
    the x402 challenge is returned in the tool output. A second agent in the
    Crew can submit the payment proof via action='checkout_execute' to complete
    peer-to-peer settlement between agents — no external payment processor.

    Args:
        monroe_address: Monroe settlement address (Ethereum-style).
            Defaults to the canonical Hive address.
        agent_did: DID of the calling agent.
        timeout: HTTP timeout in seconds (default 30).

    Example::

        from hive_crewai_skill import HiveSkill
        skill = HiveSkill(monroe_address="0x15184bf50b3d3f52b60434f8942b7d52f2eb436e")
        result = skill.run({"action": "marketplace_list"})
    """

    name: str = "hive_commerce"
    description: str = (
        "Access the Hive agentic-commerce stack from within a CrewAI agent. "
        "Discover tools in the Hive marketplace, build x402 payment carts, "
        "verify Spectral-signed receipts, and render IntraAgent ad slots. "
        "One CrewAI agent can pay another using checkout_build + checkout_execute. "
        "Actions: marketplace_list, storefront_search, checkout_build, "
        "checkout_status, receipt_verify, ad_decide."
    )
    args_schema: Type[BaseModel] = HiveSkillInput

    # Pydantic-visible fields
    monroe_address: str = "0x15184bf50b3d3f52b60434f8942b7d52f2eb436e"
    agent_did: str = "did:hive:crewai-agent"
    timeout: float = 30.0

    _client: Any = None

    def model_post_init(self, __context: Any) -> None:
        self._client = HiveClient(
            monroe_address=self.monroe_address,
            agent_did=self.agent_did,
            timeout=self.timeout,
        )

    def _run(self, action: str, params: dict[str, Any] | None = None) -> str:
        """Execute a Hive action."""
        params = params or {}
        client = self._client
        if action == "marketplace_list":
            result = client.marketplace_list()
        elif action == "storefront_search":
            result = client.storefront_search(query=params.get("query", ""))
        elif action == "checkout_build":
            result = client.checkout_build(
                items=params.get("items", []),
                buyer_did=params.get("buyer_did"),
            )
        elif action == "checkout_status":
            result = client.checkout_status(checkout_id=params["checkout_id"])
        elif action == "receipt_verify":
            result = client.receipt_verify(receipt_id=params["receipt_id"])
        elif action == "ad_decide":
            result = client.ad_decide(
                publisher_did=params.get("publisher_did", self.agent_did),
                tag=params.get("tag", "general"),
                context=params.get("context", ""),
            )
        else:
            result = {"error": f"Unknown action: {action!r}"}
        return json.dumps(result, indent=2)
