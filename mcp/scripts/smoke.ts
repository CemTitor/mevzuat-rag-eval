// stdio üzerinden uçtan uca deneme: sunucuyu alt süreç olarak başlatır, araçları listeler ve çağırır.
//   npm run smoke          (Python API http://localhost:8000'de çalışıyor olmalı)
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const transport = new StdioClientTransport({
  command: process.execPath,
  args: ["src/server.ts"],
  stderr: "inherit", // sunucu logları (stderr) görünsün; stdout protokole ayrılmış
});
const client = new Client({ name: "smoke", version: "0" });
await client.connect(transport);

const { tools } = await client.listTools();
console.log("Araçlar:", tools.map((t) => t.name).join(", "));

const show = (label: string, r: Awaited<ReturnType<typeof client.callTool>>) => {
  const t = (r.content as { text: string }[])[0].text;
  console.log(`\n== ${label}${r.isError ? " (isError)" : ""}\n${t.slice(0, 500)}${t.length > 500 ? " …" : ""}`);
};

show("search_mevzuat", await client.callTool({
  name: "search_mevzuat",
  arguments: { question: "Deprem sonrası acil alımda ihale ilanı gerekir mi?", n: 3 },
}));
show("get_madde 4734/21", await client.callTool({ name: "get_madde", arguments: { kanun: "4734", madde: "21" } }));
show("get_madde 4734/999", await client.callTool({ name: "get_madde", arguments: { kanun: "4734", madde: "999" } }));

await client.close();
