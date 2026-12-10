// Agent döngüsü testleri: gerçek model yerine senaryolu sahte model, gerçek MCP sunucusu (bellek içi) + sahte API.
import assert from "node:assert/strict";
import { test } from "node:test";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { type Chat, type Message, type OllamaTool, argumentHint, listOllamaTools, repairArgs, runAgent } from "../src/agent.ts";
import { registerTools } from "../src/tools.ts";

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

// Sahte Python API: /sql ilk sorguda hata, düzeltilmiş sorguda sonuç; /madde metin.
function fakeApi(url: URL, init?: RequestInit): Response {
  if (url.pathname === "/sql") {
    const { sql } = JSON.parse(String(init?.body));
    return sql.includes("JOIN")
      ? json({ columns: ["kanun_no", "n"], rows: [["657", 239]], truncated: false })
      : json({ detail: "SQL hatası: no such column: kabul_tarihi" }, 400);
  }
  if (url.pathname === "/madde") return json([{ source: "4734_k", madde: "MADDE 21", occurrence: 0, text: "pazarlık usulü" }]);
  return json({ hits: [] });
}

async function client(): Promise<Client> {
  const server = new McpServer({ name: "t", version: "0" });
  registerTools(server, (async (i: string | URL | Request, init?: RequestInit) => fakeApi(new URL(String(i)), init)) as typeof fetch);
  const [a, b] = InMemoryTransport.createLinkedPair();
  const c = new Client({ name: "t", version: "0" });
  await Promise.all([server.connect(a), c.connect(b)]);
  return c;
}

// Senaryolu sahte model: sıradaki cevabı döner, gördüğü mesajları kaydeder.
function scripted(replies: Message[]): Chat & { seen: Message[][] } {
  const seen: Message[][] = [];
  const fn: Chat = async (messages) => {
    seen.push(structuredClone(messages));
    return replies.shift() ?? { role: "assistant", content: "bitti" };
  };
  return Object.assign(fn, { seen });
}
const call = (name: string, args: Record<string, unknown>): Message =>
  ({ role: "assistant", content: "", tool_calls: [{ function: { name, arguments: args } }] });

test("MCP araç listesi Ollama formatına çevriliyor ($schema atılıyor)", async () => {
  const tools = await listOllamaTools(await client());
  assert.deepEqual(tools.map((t) => t.function.name).sort(), ["get_madde", "query_db", "search_mevzuat"]);
  const q = tools.find((t) => t.function.name === "query_db")!.function.parameters as Record<string, unknown>;
  assert.equal("$schema" in q, false);
  assert.deepEqual(q.required, ["sql"]);
});

test("hata alınca model aynı aracı düzeltip tekrar çağırabiliyor; hata metni modele geri veriliyor", async () => {
  const chat = scripted([
    call("query_db", { sql: "SELECT kabul_tarihi FROM maddeler" }),
    call("query_db", { sql: "SELECT k.kanun_no, COUNT(*) FROM kanunlar k JOIN maddeler m USING(kanun_no)" }),
    { role: "assistant", content: "En eski 657, 239 madde." },
  ]);
  const r = await runAgent("en eski kanun?", await client(), chat);
  assert.equal(r.answer, "En eski 657, 239 madde.");
  assert.deepEqual(r.steps.map((s) => s.isError), [true, false]);
  const toolMsg = chat.seen[1].at(-1)!;
  assert.equal(toolMsg.role, "tool");
  assert.match(toolMsg.content, /^HATA: .*kabul_tarihi/);
});

test("iç içe gönderilen argüman onarılıyor ve kayda geçiyor", async () => {
  const chat = scripted([call("get_madde", { "kanun madde": { kanun: "4734", madde: "21" } }), { role: "assistant", content: "ok" }]);
  const r = await runAgent("21. madde?", await client(), chat);
  assert.deepEqual(r.steps[0].args, { kanun: "4734", madde: "21" });
  assert.equal(r.steps[0].repaired, true);
  assert.equal(r.steps[0].isError, false);
});

test("adım sınırı sonsuz araç döngüsünü durduruyor", async () => {
  const forever = (async () => call("get_madde", { kanun: "4734", madde: "21" })) as Chat;
  const r = await runAgent("x", await client(), forever);
  assert.equal(r.stoppedBy, "max_steps");
  assert.equal(r.modelCalls, 6);
});

const TOOLS: OllamaTool[] = [{ type: "function", function: { name: "get_madde", description: "", parameters: {
  type: "object", properties: { kanun: { type: "string", enum: ["4734", "657"] }, madde: { type: "string" } }, required: ["kanun", "madde"] } } }];

test("repairArgs yalnızca iç içe durumda dokunuyor", () => {
  const ok = { kanun: "4734", madde: "21" };
  assert.equal(repairArgs(TOOLS, "get_madde", ok), ok);                           // doğru argüman: aynı nesne
  assert.deepEqual(repairArgs(TOOLS, "get_madde", { x: ok }), ok);                // iç içe: onarılır
  const partial = { x: { kanun: "4734" } };
  assert.equal(repairArgs(TOOLS, "get_madde", partial), partial);                 // zorunlu alan eksik: dokunulmaz
});

test("argumentHint beklenen düz biçimi ve bilinmeyen aracı söylüyor", () => {
  assert.match(argumentHint(TOOLS, "get_madde"), /"kanun": "4734" \| "657", "madde": string/);
  assert.match(argumentHint(TOOLS, "yok"), /Böyle bir araç yok. Araçlar: get_madde/);
});

test("onStep her araç adımında çağrılıyor (arayüz canlı gösterim)", async () => {
  const seen: string[] = [];
  const chat = scripted([call("get_madde", { kanun: "4734", madde: "21" }), { role: "assistant", content: "ok" }]);
  await runAgent("21?", await client(), chat, () => {}, (s) => seen.push(s.tool));
  assert.deepEqual(seen, ["get_madde"]);
});
