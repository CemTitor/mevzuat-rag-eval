// Agent eval'i: eval/agent.jsonl'deki çok adımlı soruları uçtan uca çalıştırır (MCP stdio + Ollama).
//   npm run agent:eval -- --name phase3_agent_v1
// Ölçülenler (kodla):
//   - doğru araç: kullanılan araçlar, kabul edilen araç kümelerinden en az birini kapsıyor mu
//   - bilgi: cevap, beklenen bilgilerin (regex) hepsini içeriyor mu (sorunun her parçası cevaplandı mı)
//   - araç hatası, argüman onarımı, adım sayısı, süre
// Çıktı: results/<ad>/{answers.jsonl, metrics.json, rapor.md}
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { MODEL, runAgent, type Step, SYSTEM_VERSION } from "../src/agent.ts";

type Row = {
  id: string; question: string; answer: string; used: string[]; steps: Step[]; stoppedBy: string;
  tool_ok: boolean; facts_ok: boolean; missing_facts: string[]; tool_errors: number; repaired: number;
  model_calls: number; seconds: number; note: string;
};
type Q = { id: string; question: string; tools_any_of: string[][]; facts: string[]; note: string };

const name = process.argv[process.argv.indexOf("--name") + 1];
if (!process.argv.includes("--name") || !name) {
  console.error("Kullanım: npm run agent:eval -- --name phase3_agent_v1");
  process.exit(2);
}
const raw = readFileSync("../eval/agent.jsonl");
const questions = raw.toString("utf-8").split("\n").filter((l) => l.trim()).map((l) => JSON.parse(l) as Q);

const client = new Client({ name: "agent-eval", version: "0" });
await client.connect(new StdioClientTransport({ command: process.execPath, args: ["src/server.ts"], stderr: "ignore" }));

const rows: Row[] = [];
const t0 = performance.now();
for (const q of questions) {
  const t = performance.now();
  const r = await runAgent(q.question, client);
  const used = [...new Set(r.steps.map((s) => s.tool))];
  const toolOk = q.tools_any_of.some((set) => set.every((tool) => used.includes(tool)));
  const missing = q.facts.filter((f) => !new RegExp(f, "i").test(r.answer));
  const row: Row = {
    id: q.id, question: q.question, answer: r.answer, used, steps: r.steps, stoppedBy: r.stoppedBy,
    tool_ok: toolOk, facts_ok: missing.length === 0, missing_facts: missing,
    tool_errors: r.steps.filter((s) => s.isError).length, repaired: r.steps.filter((s) => s.repaired).length,
    model_calls: r.modelCalls, seconds: Math.round((performance.now() - t) / 100) / 10, note: q.note,
  };
  rows.push(row);
  console.log(`${q.id} araç ${toolOk ? "ok" : "YANLIŞ"} · bilgi ${row.facts_ok ? "ok" : `EKSİK ${missing.join(", ")}`} · ` +
    `${used.join("+") || "araçsız"} · hata ${row.tool_errors} · onarım ${row.repaired} · ${row.seconds} sn`);
}
await client.close();

const n = rows.length;
const sum = (f: (r: Row) => number | boolean) => rows.reduce((a, r) => a + Number(f(r)), 0);
const summary = {
  n, dogru_arac: sum((r) => r.tool_ok), tam_bilgi: sum((r) => r.facts_ok), ikisi_de: sum((r) => r.tool_ok && r.facts_ok),
  arac_hatasi: sum((r) => r.tool_errors), onarim: sum((r) => r.repaired), adim_siniri: sum((r) => r.stoppedBy === "max_steps"),
  ort_sn: Math.round((sum((r) => r.seconds) / n) * 10) / 10,
};
const meta = {
  name, date: new Date().toISOString().slice(0, 10), model: MODEL, system_prompt: SYSTEM_VERSION,
  questions: "eval/agent.jsonl", hash: createHash("sha256").update(raw).digest("hex").slice(0, 10),
  seconds: Math.round((performance.now() - t0) / 1000),
};

const out = `../results/${name}`;
mkdirSync(out, { recursive: true });
writeFileSync(`${out}/answers.jsonl`, rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
writeFileSync(`${out}/metrics.json`, JSON.stringify({ meta, summary }, null, 2) + "\n");

const L = [
  `# Agent raporu: ${name}`, "",
  `- **Tarih:** ${meta.date} | **Model:** \`${MODEL}\` | **Sistem prompt'u:** \`${SYSTEM_VERSION}\``,
  `- **Soru seti:** ${n} soru (hash \`${meta.hash}\`) | **Toplam:** ${meta.seconds} sn | **Ort.:** ${summary.ort_sn} sn/soru`, "",
  "| Doğru araç | Tam bilgi | İkisi de | Araç hatası | Argüman onarımı | Adım sınırı |",
  "|---|---|---|---|---|---|",
  `| ${summary.dogru_arac} / ${n} | ${summary.tam_bilgi} / ${n} | **${summary.ikisi_de} / ${n}** | ${summary.arac_hatasi} | ${summary.onarim} | ${summary.adim_siniri} |`,
  "", "- **Doğru araç:** kullanılan araçlar, soru için kabul edilen araç kümelerinden birini kapsıyor.",
  "- **Tam bilgi:** cevap, sorunun her parçası için beklenen bilgiyi içeriyor (regex). İçeriğin tamamen doğru olduğunu garanti etmez; aşağıda elle bakılır.",
  "- **Argüman onarımı:** model argümanı iç içe gönderdi, agent düzeltti (`repairArgs`).", "",
  "## Sorular", "",
];
for (const r of rows) {
  L.push(`### ${r.id} ${r.tool_ok && r.facts_ok ? "✅" : "❌"}`, "", `**Soru:** ${r.question}  `,
    `**Araçlar:** ${r.steps.map((s) => `\`${s.tool}(${JSON.stringify(s.args)})\`${s.isError ? " HATA" : ""}${s.repaired ? " (onarıldı)" : ""}`).join(" → ") || "yok"}  `,
    ...(r.missing_facts.length ? [`**Eksik bilgi:** ${r.missing_facts.join(", ")}  `] : []),
    `**Not:** ${r.note}`, "", "> " + r.answer.replace(/\n/g, "\n> "), "");
}
writeFileSync(`${out}/rapor.md`, L.join("\n") + "\n");
console.log(`\n${name}: doğru araç ${summary.dogru_arac}/${n}, tam bilgi ${summary.tam_bilgi}/${n}, ikisi de ${summary.ikisi_de}/${n} -> results/${name}/`);
