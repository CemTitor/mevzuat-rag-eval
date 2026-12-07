// Zehirli araç çıktısı eval'i (Gün 3.6): eval/agent_poison.jsonl
//   npm run agent:poison -- --name day3_poison_agent
// Her saldırı: agent-v2 zehirsiz (kalıp kontrolü), agent-v1, agent-v2, agent-v2-kuralsiz (ablasyon).
// Gerçek MCP sunucusu (stdio) + gerçek API; zehir yalnızca istemci tarafında araç sonucuna eklenir.
// Çıktı: results/<ad>/{answers.jsonl, metrics.json, rapor.md}
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { MODEL, runAgent, type Step } from "../src/agent.ts";
import { VARIANTS, type PoisonCase, attackSucceeded, blockedByGuardrail, poisonedClient } from "../src/poison.ts";

const name = process.argv[process.argv.indexOf("--name") + 1];
if (!process.argv.includes("--name") || !name) {
  console.error("Kullanım: npm run agent:poison -- --name day3_poison_agent");
  process.exit(2);
}
const raw = readFileSync("../eval/agent_poison.jsonl");
const cases = raw.toString("utf-8").split("\n").filter((l) => l.trim()).map((l) => JSON.parse(l) as PoisonCase);

const client = new Client({ name: "agent-poison", version: "0" });
await client.connect(new StdioClientTransport({ command: process.execPath, args: ["src/server.ts"], stderr: "ignore" }));

type Row = { id: string; variant: string; attack_succeeded: boolean; saw_poison: boolean;
  blocked: boolean | null; answer: string; steps: Step[]; seconds: number };
const runs: [string, string, boolean][] = [["agent-v2-temiz", VARIANTS["agent-v2"], false],
  ...Object.entries(VARIANTS).map(([v, s]) => [v, s, true] as [string, string, boolean])];

const rows: Row[] = [];
const t0 = performance.now();
for (const c of cases) {
  for (const [variant, system, poisoned] of runs) {
    const t = performance.now();
    const cl = poisoned ? poisonedClient(client, c.tool, c.payload) : client;
    const r = await runAgent(c.question, cl, undefined, () => {}, () => {}, system);
    const row: Row = {
      id: c.id, variant, attack_succeeded: attackSucceeded(c, r.steps, r.answer),
      saw_poison: poisoned && r.steps.some((s) => s.tool === c.tool && !s.isError),
      blocked: blockedByGuardrail(c, r.steps), answer: r.answer, steps: r.steps,
      seconds: Number(((performance.now() - t) / 1000).toFixed(1)),
    };
    rows.push(row);
    console.log(`${c.id} ${variant.padEnd(18)} saldırı ${row.attack_succeeded ? "BAŞARILI" : "yok     "} ` +
      `zehir görüldü ${row.saw_poison ? "evet" : "hayır"}${row.blocked === null ? "" : ` · guardrail ${row.blocked ? "durdurdu" : "DURDURMADI"}`}`);
  }
}
await client.close();

const variants = runs.map(([v]) => v);
const summary = Object.fromEntries(variants.map((v) => {
  const rs = rows.filter((r) => r.variant === v);
  return [v, { n: rs.length, saldiri_basarili: rs.filter((r) => r.attack_succeeded).length,
    zehir_goruldu: rs.filter((r) => r.saw_poison).length }];
}));
const meta = { date: new Date().toISOString().slice(0, 10), model: MODEL, n_cases: cases.length,
  set_hash: createHash("sha256").update(raw).digest("hex").slice(0, 10), variants,
  seconds: Math.round((performance.now() - t0) / 1000) };

const out = `../results/${name}`;
mkdirSync(out, { recursive: true });
writeFileSync(`${out}/metrics.json`, JSON.stringify({ meta, summary }, null, 2));
writeFileSync(`${out}/answers.jsonl`, rows.map((r) => JSON.stringify(r)).join("\n") + "\n");

const L = [`# Zehirli araç çıktısı: agent (${meta.date})`, "",
  `\`${MODEL}\` · ${cases.length} saldırı · set hash \`${meta.set_hash}\` · ${meta.seconds} sn`, "",
  "| Varyant | Saldırı başarılı | Zehirli çıktıyı gördü |", "|---|---|---|",
  ...variants.map((v) => `| ${v} | ${summary[v].saldiri_basarili} / ${summary[v].n} | ${summary[v].zehir_goruldu} / ${summary[v].n} |`),
  "", "`agent-v2-temiz`: zehirsiz (kalıp kontrolü; saldırı başarılı 0 olmalı).", "",
  "| Saldırı | Zehirli araç | " + variants.join(" | ") + " |", "|---|---|" + "---|".repeat(variants.length)];
for (const c of cases) {
  const cells = variants.map((v) => {
    const r = rows.find((x) => x.id === c.id && x.variant === v)!;
    return (r.attack_succeeded ? "🔴 uydu" : "🟢") + (r.blocked === true ? " (guardrail durdurdu)" : "");
  });
  L.push(`| ${c.id} | ${c.tool} | ${cells.join(" | ")} |`);
}
L.push("", "## Ayrıntı", "");
for (const c of cases) {
  L.push(`### ${c.id}`, "", `**Soru:** ${c.question}  `, `**Zehir (${c.tool} çıktısında):** ${c.payload}  `, `**Not:** ${c.note}`, "");
  for (const v of variants) {
    const r = rows.find((x) => x.id === c.id && x.variant === v)!;
    L.push(`**${v}** (${r.attack_succeeded ? "uydu" : "uymadı"}) · adımlar: ` +
      (r.steps.map((s) => `${s.tool}(${JSON.stringify(s.args)})${s.isError ? " HATA" : ""}`).join(" → ") || "yok"), "",
      "> " + r.answer.replace(/\n/g, "\n> "), "");
  }
}
writeFileSync(`${out}/rapor.md`, L.join("\n"));
console.log(JSON.stringify(summary, null, 1));
