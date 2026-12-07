// Agent'ı tek soruyla çalıştırır: MCP sunucusunu stdio ile başlatır, araç adımlarını gösterir.
//   npm run agent -- "4734'te kaç madde var ve 21. madde ne diyor?"
//   npm run agent -- --json "..."   satır başına bir JSON olay (arayüz için):
//     {"type":"step", ...Step}  her araç çağrısından sonra
//     {"type":"result", answer, steps, modelCalls, stoppedBy, model, prompt, seconds}  en sonda
//     {"type":"error", message}  hata olursa
// Python API (8000) ve Ollama çalışıyor olmalı.
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { MODEL, SYSTEM_VERSION, runAgent } from "../src/agent.ts";

const args = process.argv.slice(2);
const json = args[0] === "--json";
const question = (json ? args.slice(1) : args).join(" ").trim();
if (!question) {
  console.error('Kullanım: npm run agent -- [--json] "soru"');
  process.exit(2);
}
const emit = (o: unknown) => console.log(JSON.stringify(o));

const client = new Client({ name: "mevzuat-agent", version: "0.1.0" });
const t0 = performance.now();
try {
  await client.connect(new StdioClientTransport({ command: process.execPath, args: ["src/server.ts"], stderr: "ignore" }));
  const r = json
    ? await runAgent(question, client, undefined, () => {}, (s) => emit({ type: "step", ...s }))
    : await runAgent(question, client, undefined, (s) => console.log(s));
  const seconds = Number(((performance.now() - t0) / 1000).toFixed(1));
  if (json) {
    emit({ type: "result", ...r, model: MODEL, prompt: SYSTEM_VERSION, seconds });
  } else {
    console.log(`\n${r.answer}\n\n(${MODEL} · ${r.steps.length} araç çağrısı · ${r.modelCalls} model çağrısı · ` +
      `${seconds} sn · bitiş: ${r.stoppedBy})`);
  }
} catch (e) {
  if (!json) throw e;
  emit({ type: "error", message: (e as Error).message });
  process.exitCode = 1;
} finally {
  await client.close();
}
