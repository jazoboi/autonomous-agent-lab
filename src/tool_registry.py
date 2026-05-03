"""
Dynamic tool registry for MCP agents.

Manages tool discovery, registration, and lifecycle across
multiple MCP server instances.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Awaitable

logger = logging.getLogger(__name__)


@dataclass
class ToolDefinition:
    """Schema for a registered tool."""
    name: str
    description: str
    input_schema: dict[str, Any]
    handler: Callable[..., Awaitable[Any]]
    source: str = "local"
    version: str = "1.0.0"
    tags: list[str] = field(default_factory=list)


class ToolRegistry:
    """Central registry for all agent-accessible tools.

    Supports dynamic registration, tagging, and lookup by
    capability or domain.
    """

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        """Register a new tool."""
        self._tools[tool.name] = tool
        logger.info("Registered tool: %s (source=%s)", tool.name, tool.source)

    def get(self, name: str) -> ToolDefinition | None:
        """Retrieve a tool by name."""
        return self._tools.get(name)

    def search(self, query: str = "", tags: list[str] | None = None) -> list[ToolDefinition]:
        """Search tools by keyword or tag."""
        results = list(self._tools.values())

        if query:
            query_lower = query.lower()
            results = [
                t for t in results
                if query_lower in t.name.lower() or query_lower in t.description.lower()
            ]

        if tags:
            results = [
                t for t in results
                if any(tag in t.tags for tag in tags)
            ]

        return results

    def to_openai_tools(self) -> list[dict]:
        """Export all tools as OpenAI function-calling format."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.input_schema,
                },
            }
            for t in self._tools.values()
        ]

    @property
    def count(self) -> int:
        return len(self._tools)
