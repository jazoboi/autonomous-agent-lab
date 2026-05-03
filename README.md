# Autonomous Agent Lab — Model Context Protocol (MCP)

> Multi-agent orchestration framework using the OpenAI Agents SDK and MCP to autonomously route queries across Databricks Genie Spaces and external APIs.

## Role
**Independent AI Researcher** — Designed and built the full MCP server architecture.

## Overview
Custom MCP servers that enable LLMs to autonomously route queries across multiple Databricks Genie spaces, file systems, and external APIs with tool-use orchestration.

## Architecture
```
User Query → Agent Router → Tool Selection
                              ├── MCP Server: Genie (Telecom)
                              ├── MCP Server: Genie (Survey)
                              ├── MCP Server: File System
                              └── MCP Server: External API
                                      ↓
                          Response Aggregator → Formatted Output
```

## Key Features
- **Multi-Agent Routing** — Routes queries to the best-fit Genie Space or tool
- **MCP Protocol** — Standard interface for tool registration and invocation
- **Parallel Execution** — Concurrent MCP connections for sub-3s latency
- **Dynamic Tool Discovery** — Agents self-register capabilities at startup
- **Guardrails** — Built-in output validation and safety checks

## Tech Stack
`OpenAI Agents SDK` · `MCP Protocol` · `Databricks Apps` · `Python` · `asyncio`

## Impact
- **94% routing accuracy** across 2 production Genie spaces
- Average end-to-end response time **under 3 seconds**
- Parallel MCP connections reduce sequential bottlenecks by **60%**

## Project Structure
```
src/
├── mcp_server.py     # MCP protocol server implementation
├── agent_router.py   # Multi-agent query routing
├── tool_registry.py  # Dynamic tool registration
├── guardrails.py     # Output validation & safety
└── config.py         # Agent & space configuration
```

## License
MIT
