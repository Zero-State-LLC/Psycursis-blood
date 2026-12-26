# Additive 75-tool surface and lean `cua` profile

We keep `mcp_tool_count == 75` locked across both repos instead of adding new top-level MCP tools for the 2027 platform capabilities. New capabilities (Seat Fabric, Spatial Graph, Taint Firewall, Receipt Chain, Shadow Capture, Cognitive Cascade, Multiplayer Rooms, Colleagues) attach as additive parameters/actions on existing tools, delegate HTTP routes (`/rooms/*`, `/control/receipts`, `/control/colleagues`, `/control/seats`), and CLI verbs, leaving `pkg/psy_mcp/catalog.blood` untouched.

## Considered Options

- **Add new MCP tools in `catalog.blood`:** Touches a `pawl-blood` protected file, diverges from the Python edition, and bloats agent prompt context.
- **Additive actions + HTTP routes (chosen):** Preserves parity and ratchet guarantees with zero breaking changes.
