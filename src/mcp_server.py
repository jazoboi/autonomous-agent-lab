"""
Model Context Protocol (MCP) server implementation.

Exposes Databricks Genie Spaces and custom tools as MCP-compatible
endpoints that agents can discover and invoke.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Awaitable

logger = logging.getLogger(__name__)


@dataclass
class MCPTool:
    """Definition of an MCP-compatible tool."""
    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., Awaitable[Any]]


@dataclass
class MCPServerConfig:
    """MCP server configuration."""
    name: str
    version: str = "1.0.0"
    transport: str = "stdio"  # or "sse"


class MCPServer:
    """MCP protocol server for agent tool invocation.

    Registers tools and handles incoming requests from AI agents
    using the Model Context Protocol specification.

    Parameters
    ----------
    config : MCPServerConfig
        Server name, version, and transport settings.
    """

    def __init__(self, config: MCPServerConfig) -> None:
        self.config = config
        self._tools: dict[str, MCPTool] = {}
        self._running = False

    def register_tool(self, tool: MCPTool) -> None:
        """Register a tool that agents can invoke.

        Parameters
        ----------
        tool : MCPTool
            Tool definition with name, schema, and async handler.
        """
        self._tools[tool.name] = tool
        logger.info("Registered MCP tool: %s", tool.name)

    async def handle_request(self, method: str, params: dict) -> dict:
        """Process an incoming MCP request.

        Supports tool listing, tool invocation, and capability
        negotiation per the MCP specification.
        """
        handlers = {
            "tools/list": self._handle_list_tools,
            "tools/call": self._handle_call_tool,
            "initialize": self._handle_initialize,
        }

        handler = handlers.get(method)
        if not handler:
            return {"error": f"Unknown method: {method}"}

        return await handler(params)

    async def _handle_initialize(self, params: dict) -> dict:
        """Handle MCP initialization handshake."""
        return {
            "protocolVersion": "2024-11-05",
            "serverInfo": {
                "name": self.config.name,
                "version": self.config.version,
            },
            "capabilities": {"tools": {"listChanged": True}},
        }

    async def _handle_list_tools(self, params: dict) -> dict:
        """Return all registered tools and their schemas."""
        return {
            "tools": [
                {
                    "name": t.name,
                    "description": t.description,
                    "inputSchema": t.parameters,
                }
                for t in self._tools.values()
            ]
        }

    async def _handle_call_tool(self, params: dict) -> dict:
        """Invoke a registered tool by name."""
        tool_name = params.get("name", "")
        arguments = params.get("arguments", {})

        tool = self._tools.get(tool_name)
        if not tool:
            return {"error": f"Tool not found: {tool_name}"}

        try:
            result = await tool.handler(**arguments)
            return {"content": [{"type": "text", "text": str(result)}]}
        except Exception as e:
            logger.exception("Tool %s failed", tool_name)
            return {"error": str(e)}

    async def serve(self) -> None:
        """Start the MCP server (stdio transport)."""
        self._running = True
        logger.info("MCP server '%s' started (%s)", self.config.name, self.config.transport)
        # In production, reads from stdin and writes to stdout
        # following the MCP JSON-RPC protocol
        while self._running:
            await asyncio.sleep(0.1)
