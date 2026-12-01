"""Controlli automatici di una scheda metodologica contro il PDF e il sorgente LaTeX.

Cosa controlla (e cosa NO):
  1. impronte SHA-256 del PDF e del sorgente;
  2. per ogni voce con "Ancora": che il testo compaia nella pagina PDF citata
     (testo estratto con PDFKit di macOS; confronto senza spazi, dopo normalizzazione Unicode NFKC);
  3. per ogni blocco ```latex: che compaia identico (a meno degli spazi) nel .tex,
     e dentro l'intervallo "LaTeX righe a–b" dichiarato.
NON controlla la correttezza matematica: un esito positivo dice solo che la trascrizione
coincide con la fonte e che la pagina citata contiene l'ancora.

Uso:  python check_spec.py <scheda.md> <paper.pdf> <sorgente.tex> [ID=altro.pdf,altro.tex ...]

Con più fonti: ogni voce viene controllata contro la fonte il cui ID (es. CHS2024) è la prima
parola dopo "**Fonte:**". Le voci senza un ID corrispondente usano la prima fonte.
"""
import hashlib
import json
import re
import subprocess
import sys
import unicodedata


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def pdf_pages(path):
    """Testo di ogni pagina tramite PDFKit (JavaScript for Automation), senza dipendenze Python."""
    js = (
        'ObjC.import("PDFKit");'
        f'var d=$.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath({json.dumps(path)}));'
        "var a=[];for(var i=0;i<d.pageCount;i++){a.push(ObjC.unwrap(d.pageAtIndex(i).string));}"
        "JSON.stringify(a);"
    )
    out = subprocess.run(["osascript", "-l", "JavaScript", "-e", js], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def norm_text(s):
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("’", "'").replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", "", s)


def norm_tex(s):
    return re.sub(r"\s+", "", s)


def parse_entries(md):
    """Divide la scheda in voci '### ID — titolo'."""
    entries = []
    for block in re.split(r"(?m)^### ", md)[1:]:
        ident = block.split("—")[0].strip()
        fonte = re.search(r"\*\*Fonte:\*\*(.*)", block)
        fonte = fonte.group(1) if fonte else ""
        src_id = re.match(r"\s*([A-Za-z0-9_]+)", fonte)
        page = re.search(r"p\. (\d+)", fonte)
        lines = re.search(r"LaTeX righe (\d+)[–-](\d+)", fonte)
        anchor = re.search(r"\*\*Ancora:\*\* `([^`]+)`", block)
        latex = re.findall(r"```latex\n(.*?)```", block, re.DOTALL)
        entries.append({
            "id": ident,
            "src": src_id.group(1) if src_id else None,
            "page": int(page.group(1)) if page else None,
            "lines": (int(lines.group(1)), int(lines.group(2))) if lines else None,
            "anchor": anchor.group(1) if anchor else None,
            "latex": latex,
        })
    return entries


def load_source(pdf_path, tex_path):
    tex_lines = open(tex_path, encoding="utf-8").read().splitlines()
    return {
        "tex_lines": tex_lines,
        "tex_all": norm_tex("\n".join(tex_lines)),
        "pages": [norm_text(p) for p in pdf_pages(pdf_path)],
    }


def main(spec_path, pdf_path, tex_path, *extra):
    md = open(spec_path, encoding="utf-8").read()
    default = load_source(pdf_path, tex_path)
    sources = {}
    print("## Impronte\n")
    print(f"- PDF `{pdf_path.split('/')[-1]}`: `{sha256(pdf_path)}`")
    print(f"- Sorgente `{tex_path.split('/')[-1]}`: `{sha256(tex_path)}`")
    for spec in extra:
        sid, paths = spec.split("=", 1)
        p, t = paths.split(",", 1)
        sources[sid] = load_source(p, t)
        print(f"- [{sid}] PDF `{p.split('/')[-1]}`: `{sha256(p)}`")
        print(f"- [{sid}] Sorgente `{t.split('/')[-1]}`: `{sha256(t)}`")
    print("\n## Esiti per voce\n")
    print("| Voce | Fonte | Pagina | Ancora sulla pagina | LaTeX identico al sorgente | Dentro le righe dichiarate |")
    print("|---|---|---|---|---|---|")
    n_fail = 0
    for e in parse_entries(md):
        if not e["anchor"] and not e["latex"]:
            continue
        src = sources.get(e["src"], default)
        src_name = e["src"] if e["src"] in sources else "principale"
        pages, tex_lines, tex_all = src["pages"], src["tex_lines"], src["tex_all"]
        a = "—"
        if e["anchor"]:
            ok = e["page"] is not None and norm_text(e["anchor"]) in pages[e["page"] - 1]
            other = [i + 1 for i, p in enumerate(pages) if norm_text(e["anchor"]) in p]
            a = "✅" if ok else f"❌ (trovata a p. {other})" if other else "❌ (non trovata)"
            n_fail += not ok
        l = r = "—"
        if e["latex"]:
            found = all(norm_tex(b) in tex_all for b in e["latex"])
            l = "✅" if found else "❌"
            n_fail += not found
            if e["lines"]:
                lo, hi = e["lines"]
                window = norm_tex("\n".join(tex_lines[lo - 1:hi]))
                inside = all(norm_tex(b) in window for b in e["latex"])
                r = "✅" if inside else "❌"
                n_fail += not inside
        print(f"| {e['id']} | {src_name} | {e['page']} | {a} | {l} | {r} |")
    print(f"\nControlli falliti: **{n_fail}**")


if __name__ == "__main__":
    main(*sys.argv[1:])
