// MCP sunucusu, stdio transport.
//   npm start                 (Python API http://localhost:8000'de çalışıyor olmalı)
//   npm run inspector         (MCP Inspector arayüzü)
// stdio'da stdout JSON-RPC kanalıdır: console.log protokolü bozar, loglar stderr'e (console.error).
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { API_URL } from "./api.ts";
import { registerTools } from "./tools.ts";

export function createServer(): McpServer {
  const server = new McpServer({ name: "mevzuat-asistani", version: "0.1.0" });
  registerTools(server);
  return server;
}

const server = createServer();
await server.connect(new StdioServerTransport());
console.error(`mevzuat MCP sunucusu hazır (stdio), API: ${API_URL}`);
