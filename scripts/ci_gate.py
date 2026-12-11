"""CI regresyon kapısı (Faz 4.7): yeni eval sonucunu referansla karşılaştırır.

  uv run python -m scripts.ci_gate --run ci_dense                      # karşılaştır, kırılırsa çıkış kodu 1
  uv run python -m scripts.ci_gate --run ci_dense --write-baseline     # referansı bu sonuçla güncelle

Kural: Recall@10 (TOPLAM) referansa göre TOLERANCE sorudan fazla düşerse kapı kırılır.
100 soruda 1 soru = 0.01. Bir soruluk oynamaya izin var: çalışma ortamındaki küçük farklar (CPU'da
embedding, kütüphane sürümü) tek soruyu oynatabilir; tek soruda kırılan kapı görmezden gelinir.

Referans (eval/ci_baseline.json) CI'ın kendi ürettiği sonuçtur, geliştirme makinesinin değil:
embedding CI'da CPU'da, Mac'te Metal'de hesaplanıyor ve sıralar çok az farklı çıkabilir.
Soru seti (hash), arama yöntemi ya da koleksiyon referanstakinden farklıysa karşılaştırma yapılmaz,
kapı "referansı güncelle" diye kırılır. Bilerek yapılan değişiklik skoru değiştiriyorsa PR referansı
da günceller (--write-baseline) ve nedenini yazar.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RESULTS = Path("results")
BASELINE = Path("eval/ci_baseline.json")
GATE_METRIC = "recall@10"
TOLERANCE = 1          # en çok kaç soruluk düşüşe izin verilir
SHOWN = ("recall@1", "recall@5", "recall@10", "mrr")


def load_run(name: str) -> tuple[dict, list[dict]]:
    d = RESULTS / name
    metrics = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    rows = [json.loads(l) for l in (d / "per_question.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    return metrics, rows


def make_baseline(metrics: dict, rows: list[dict]) -> dict:
    meta, total = metrics["meta"], metrics["summary"]["TOPLAM"]
    return {
        "golden_hash": meta["golden_hash"], "retriever": meta["retriever"], "collection": meta["collection"],
        "n": total["n"], "date": meta["date"],
        "summary": {k: total[k] for k in SHOWN},
        "per_question": {r["id"]: r[GATE_METRIC] for r in rows if GATE_METRIC in r},
    }


def compare(base: dict, metrics: dict, rows: list[dict], tolerance: int = TOLERANCE) -> tuple[bool, str]:
    """(geçti mi, Markdown rapor). Saf fonksiyon, test edilir."""
    meta, total = metrics["meta"], metrics["summary"]["TOPLAM"]
    L = ["## Retrieval regression gate", ""]
    mismatch = [(k, base[k], meta[k]) for k in ("golden_hash", "retriever", "collection") if base[k] != meta[k]]
    if mismatch:
        L += ["❌ **Karşılaştırılamaz:** referans başka bir ayarla üretilmiş.", ""]
        L += [f"- `{k}`: referans `{b}`, bu çalıştırma `{n}`" for k, b, n in mismatch]
        L += ["", "Soru seti ya da ayar bilerek değiştiyse referansı güncelle: "
                  "`uv run python -m scripts.ci_gate --run <ad> --write-baseline` (CI'ın ürettiği sonuçla)."]
        return False, "\n".join(L)

    n = total["n"]
    lost = (base["summary"][GATE_METRIC] - total[GATE_METRIC]) * n   # soru cinsinden düşüş
    ok = lost <= tolerance + 1e-9
    L += [f"{'✅ Geçti' if ok else '❌ Kırıldı'}: {GATE_METRIC} referansa göre "
          f"{lost:+.1f} soru {'düştü' if lost > 0 else 'değişti'} (izin: en çok {tolerance} soru). "
          f"Soru seti `{meta['golden_hash']}`, `{meta['retriever']}`, {n} soru.", "",
          "| Metrik | Referans | Bu PR | Fark |", "|---|---|---|---|"]
    for k in SHOWN:
        b, v = base["summary"][k], total[k]
        mark = " ⬅ kapı" if k == GATE_METRIC else ""
        L.append(f"| {k}{mark} | {b:.3f} | {v:.3f} | {v - b:+.3f} |")

    now = {r["id"]: r for r in rows if GATE_METRIC in r}
    worse = sorted(i for i in now if i in base["per_question"] and now[i][GATE_METRIC] < base["per_question"][i])
    better = sorted(i for i in now if i in base["per_question"] and now[i][GATE_METRIC] > base["per_question"][i])
    if worse:
        L += ["", f"**{GATE_METRIC}'da düşen sorular ({len(worse)}):**", ""]
        for i in worse:
            r = now[i]
            exp = ", ".join(f"{e['source'].split('_')[0]} {e['madde']}" for e in r["expected"])
            L.append(f"- `{i}` {r['question']} (beklenen {exp}; sıra {r['ranks']})")
    if better:
        L += ["", f"Yükselen sorular ({len(better)}): " + ", ".join(f"`{i}`" for i in better)]
    L += ["", f"Referans: `eval/ci_baseline.json` ({base['date']})."]
    return ok, "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="results/ altındaki çalıştırma adı")
    ap.add_argument("--baseline", default=str(BASELINE))
    ap.add_argument("--report", help="Markdown raporun yazılacağı dosya (PR yorumu için)")
    ap.add_argument("--write-baseline", action="store_true", help="referansı bu çalıştırmayla güncelle")
    a = ap.parse_args()

    metrics, rows = load_run(a.run)
    path = Path(a.baseline)
    if a.write_baseline:
        path.write_text(json.dumps(make_baseline(metrics, rows), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Referans yazıldı: {path}")
        return
    if not path.exists():
        report = ("## Retrieval regression gate\n\n⚠️ Referans yok (`eval/ci_baseline.json`). Bu çalıştırmanın "
                  "sonucu artefakt olarak yüklendi; referans yapmak için `--write-baseline` ile üretip commit'le.")
        ok = True
    else:
        ok, report = compare(json.loads(path.read_text(encoding="utf-8")), metrics, rows)
    print(report)
    if a.report:
        Path(a.report).write_text(report + "\n", encoding="utf-8")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
