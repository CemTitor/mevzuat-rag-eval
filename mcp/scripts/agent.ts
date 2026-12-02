// Agent'ı tek soruyla çalıştırır: MCP sunucusunu stdio ile başlatır, araç adımlarını gösterir.
//   npm run agent -- "4734'te kaç madde var ve 21. madde ne diyor?"
// Python API (8000) ve Ollama çalışıyor olmalı.
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { MODEL, runAgent } from "../src/agent.ts";

const question = process.argv.slice(2).join(" ").trim();
if (!question) {
  console.error('Kullanım: npm run agent -- "soru"');
  process.exit(2);
}

const client = new Client({ name: "mevzuat-agent", version: "0.1.0" });
await client.connect(new StdioClientTransport({ command: process.execPath, args: ["src/server.ts"], stderr: "ignore" }));
const t0 = performance.now();
const r = await runAgent(question, client, undefined, (s) => console.log(s));
console.log(`\n${r.answer}\n\n(${MODEL} · ${r.steps.length} araç çağrısı · ${r.modelCalls} model çağrısı · ` +
  `${((performance.now() - t0) / 1000).toFixed(1)} sn · bitiş: ${r.stoppedBy})`);
await client.close();
