// MCP protokolü üzerinden uçtan uca test: Client <-> InMemoryTransport <-> McpServer.
// Python API'si yerine sahte fetch (servisler kapalıyken de çalışır).
import assert from "node:assert/strict";
import { test } from "node:test";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { InMemoryTransport } from "@modelcontextprotocol/sdk/inMemory.js";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { registerTools } from "../src/tools.ts";

type Handler = (url: URL, init?: RequestInit) => Response;

async function connect(handler: Handler) {
  const fakeFetch = (async (input: string | URL | Request, init?: RequestInit) =>
    handler(new URL(String(input)), init)) as typeof fetch;
  const server = new McpServer({ name: "test", version: "0" });
  registerTools(server, fakeFetch);
  const [a, b] = InMemoryTransport.createLinkedPair();
  const client = new Client({ name: "test-client", version: "0" });
  await Promise.all([server.connect(a), client.connect(b)]);
  return client;
}

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

function text(r: Awaited<ReturnType<Client["callTool"]>>): string {
  return (r.content as { text: string }[])[0].text;
}

test("araçlar listeleniyor ve salt-okunur işaretli", async () => {
  const c = await connect(() => json({}));
  const { tools } = await c.listTools();
  assert.deepEqual(tools.map((t) => t.name).sort(), ["get_madde", "query_db", "search_mevzuat"]);
  assert.ok(tools.every((t) => t.annotations?.readOnlyHint === true));
});

test("search_mevzuat API'ye soruyu gönderiyor ve numaralı liste dönüyor", async () => {
  let sent: unknown;
  const c = await connect((url, init) => {
    assert.equal(url.pathname, "/search");
    sent = JSON.parse(String(init?.body));
    return json({ hits: [{ source: "4734_kamu_ihale_kanunu", madde: "MADDE 21", text: "pazarlık usulü" }] });
  });
  const r = await c.callTool({ name: "search_mevzuat", arguments: { question: "pazarlık?" } });
  assert.deepEqual(sent, { question: "pazarlık?", n: 5, retriever: "dense" });
  assert.equal(text(r), "[1] 4734 MADDE 21\npazarlık usulü");
  assert.deepEqual(r.structuredContent, { hits: [{ kanun: "4734", madde: "MADDE 21" }] });
});

test("get_madde tam metni getiriyor; bulunamazsa isError", async () => {
  const c = await connect((url) =>
    url.searchParams.get("madde") === "21"
      ? json([{ source: "4734_k", madde: "MADDE 21", occurrence: 0, text: "Madde 21- ..." }])
      : json({ detail: "4734 sayılı kanunda '999' bulunamadı" }, 404),
  );
  assert.equal(text(await c.callTool({ name: "get_madde", arguments: { kanun: "4734", madde: "21" } })),
    "4734 MADDE 21\nMadde 21- ...");
  const miss = await c.callTool({ name: "get_madde", arguments: { kanun: "4734", madde: "999" } });
  assert.equal(miss.isError, true);
  assert.match(text(miss), /bulunamadı/);
});

test("kanun ve madde sayı olarak gelse de çalışıyor (LLM'ler böyle gönderebilir)", async () => {
  const c = await connect((url) => {
    assert.equal(url.searchParams.get("kanun"), "4982");
    return json([{ source: "4982_b", madde: "MADDE 11", occurrence: 0, text: "onbeş iş günü" }]);
  });
  const r = await c.callTool({ name: "get_madde", arguments: { kanun: 4982, madde: 11 } });
  assert.equal(r.isError, undefined);
});

test("bilinmeyen kanun numarası şema tarafından reddediliyor", async () => {
  const c = await connect(() => json([]));
  const r = await c.callTool({ name: "get_madde", arguments: { kanun: "5237", madde: "1" } });
  assert.equal(r.isError, true);
});

test("API kapalıysa anlaşılır hata (isError), sunucu çökmüyor", async () => {
  const c = await connect(() => {
    throw new TypeError("fetch failed");
  });
  const r = await c.callTool({ name: "search_mevzuat", arguments: { question: "x" } });
  assert.equal(r.isError, true);
  assert.match(text(r), /ulaşılamadı.*uvicorn/s);
});

test("query_db tabloyu metin olarak dönüyor, reddedilen sorgu isError", async () => {
  const c = await connect((url, init) => {
    assert.equal(url.pathname, "/sql");
    const { sql } = JSON.parse(String(init?.body));
    return sql.startsWith("SELECT")
      ? json({ columns: ["tur", "n"], rows: [["asil", 70], ["ek", 13]], truncated: false })
      : json({ detail: "Yalnızca SELECT (veya WITH ... SELECT) sorguları çalıştırılabilir." }, 400);
  });
  const ok = await c.callTool({ name: "query_db", arguments: { sql: "SELECT tur, COUNT(*) n FROM maddeler GROUP BY tur" } });
  assert.equal(text(ok), "tur | n\nasil | 70\nek | 13");
  const bad = await c.callTool({ name: "query_db", arguments: { sql: "DROP TABLE maddeler" } });
  assert.equal(bad.isError, true);
  assert.match(text(bad), /Yalnızca SELECT/);
});
