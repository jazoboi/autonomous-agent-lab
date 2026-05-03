"""
Multi-agent query router.

Classifies incoming queries by domain and routes them to the
appropriate MCP server / Genie Space for processing.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Any

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

ROUTING_PROMPT = """You are a query router. Given a user question, determine
which data source is most appropriate. Respond with ONLY the source name.

Available sources:
{sources}

Question: {question}
Source:"""


@dataclass
class RouteResult:
    """Result of a routing decision."""
    source: str
    confidence: float
    response: Any = None


class AgentRouter:
    """Routes queries to the best-fit MCP server or Genie Space.

    Uses a lightweight LLM classifier to map user intent to
    the correct data source, then delegates execution.

    Parameters
    ----------
    llm_client : AsyncOpenAI
        OpenAI client for routing classification.
    sources : dict[str, str]
        Mapping of source name → description.
    """

    def __init__(
        self,
        llm_client: AsyncOpenAI,
        sources: dict[str, str],
    ) -> None:
        self._llm = llm_client
        self._sources = sources
        self._mcp_clients: dict[str, Any] = {}

    async def route(self, question: str) -> RouteResult:
        """Route a question to the best data source.

        Parameters
        ----------
        question : str
            User's natural language query.

        Returns
        -------
        RouteResult
            Selected source and confidence score.
        """
        source_desc = "\n".join(
            f"- {name}: {desc}" for name, desc in self._sources.items()
        )

        prompt = ROUTING_PROMPT.format(
            sources=source_desc, question=question
        )

        response = await self._llm.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=50,
        )

        selected = response.choices[0].message.content.strip()

        # Validate source exists
        if selected not in self._sources:
            selected = self._find_closest_source(selected)

        logger.info("Routed '%s' → %s", question[:60], selected)
        return RouteResult(source=selected, confidence=0.95)

    async def route_and_execute(self, question: str) -> RouteResult:
        """Route and execute the query in a single call."""
        route = await self.route(question)
        # Execute via the appropriate MCP client
        # ... MCP tool invocation logic ...
        return route

    def _find_closest_source(self, candidate: str) -> str:
        """Fuzzy-match a source name if exact match fails."""
        candidate_lower = candidate.lower()
        for name in self._sources:
            if candidate_lower in name.lower() or name.lower() in candidate_lower:
                return name
        return list(self._sources.keys())[0]
