// Python API istemcisi (app/api.py). MCP sunucusu arama mantığını tekrar yazmaz:
// arama, madde getirme ve doğrulama Python tarafında, burada yalnızca HTTP çağrısı var.

export const API_URL = process.env.MEVZUAT_API_URL ?? "http://localhost:8000";
const TIMEOUT_MS = 60_000;

export type Hit = { source: string; madde: string; text: string };
export type Article = { source: string; madde: string; occurrence: number; text: string };

// Node .ts dosyasını derlemeden çalıştırır (type stripping); bu yüzden yalnızca silinebilir
// TS sözdizimi kullanılır: constructor parametre özelliği (readonly status) yerine açık alan.
export class ApiError extends Error {
  status?: number;
  constructor(message: string, status?: number) {
    super(message);
    this.status = status;
  }
}

// fetch dışarıdan verilebilir: testlerde Python API'si çalışmadan sahte cevap döner.
export type Fetch = typeof fetch;

async function call<T>(f: Fetch, path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await f(`${API_URL}${path}`, { ...init, signal: AbortSignal.timeout(TIMEOUT_MS) });
  } catch (e) {
    throw new ApiError(
      `Python API'sine ulaşılamadı (${API_URL}): ${(e as Error).message}. ` +
        "Çalıştırmak için: uv run uvicorn app.api:app --port 8000",
    );
  }
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = (await res.json()) as { detail?: unknown };
      detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch {
      /* gövde JSON değil */
    }
    throw new ApiError(detail, res.status);
  }
  return (await res.json()) as T;
}

export async function search(f: Fetch, question: string, n: number, retriever: string): Promise<Hit[]> {
  const body = await call<{ hits: Hit[] }>(f, "/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, n, retriever }),
  });
  return body.hits;
}

export async function getArticle(f: Fetch, kanun: string, madde: string): Promise<Article[]> {
  const q = new URLSearchParams({ kanun, madde });
  return call<Article[]>(f, `/madde?${q}`);
}

export type SqlResult = { columns: string[]; rows: unknown[][]; truncated: boolean };

export async function sql(f: Fetch, query: string): Promise<SqlResult> {
  return call<SqlResult>(f, "/sql", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sql: query }),
  });
}
