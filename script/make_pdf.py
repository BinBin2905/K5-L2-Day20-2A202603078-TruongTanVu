"""Xuất PDF một trang cho các tài liệu gói nộp (guideline v1, present, changelog…).

Cách dùng::

    python script/make_pdf.py submission/guideline_v1.md submission/present.md
    python script/make_pdf.py submission/changelog.md --orientation landscape

Không cần pandoc/Word: script tự đổi Markdown → HTML (chỉ dùng thư viện chuẩn) rồi in
qua **Microsoft Edge ở chế độ headless** (``--print-to-pdf``). Edge được chọn vì
font hệ thống trên Windows hiển thị đúng dấu tiếng Việt; Chrome cũng dùng được nếu
đặt biến môi trường ``BROWSER_BIN``.

Markdown hỗ trợ: heading 1–4, đoạn, danh sách •/1., bảng ``|---|``, ``> `` trích dẫn,
code fence, ``---``, **đậm**, *nghiêng*, ``mã nội tuyến``, [liên kết](url).
"""

from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lib import paths as P  # noqa: E402

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

CSS = """
@page { size: A4 portrait; margin: 14mm 13mm; }
* { box-sizing: border-box; }
body { font-family: "Segoe UI", "Be Vietnam Pro", Arial, sans-serif;
       font-size: 9.3pt; line-height: 1.42; color: #16181d; margin: 0; }
h1 { font-size: 15pt; margin: 0 0 6pt; border-bottom: 2px solid #2b6cb0; padding-bottom: 3pt; }
h2 { font-size: 11.4pt; margin: 11pt 0 4pt; color: #1f4e79;
     border-bottom: 1px solid #d5dce6; padding-bottom: 2pt; }
h3 { font-size: 10pt; margin: 8pt 0 3pt; color: #2b6cb0; }
h4 { font-size: 9.4pt; margin: 6pt 0 2pt; }
p { margin: 3pt 0; }
ul, ol { margin: 3pt 0 3pt 15pt; padding: 0; }
li { margin: 1.2pt 0; }
code { font-family: "Consolas", monospace; font-size: 8.6pt;
       background: #f1f3f6; padding: 0 2pt; border-radius: 2pt; }
pre { background: #f1f3f6; border-left: 3px solid #2b6cb0; padding: 5pt 7pt;
      margin: 4pt 0; white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 8.4pt; }
blockquote { margin: 4pt 0; padding: 4pt 8pt; background: #fff8e6;
             border-left: 3px solid #d69e2e; color: #3d3315; }
table { border-collapse: collapse; width: 100%; margin: 5pt 0;
        font-size: 8.3pt; page-break-inside: avoid; }
th, td { border: 1px solid #c8d0da; padding: 2.6pt 4.5pt; vertical-align: top; }
th { background: #eef2f7; text-align: left; font-weight: 600; }
tr:nth-child(even) td { background: #fafbfd; }
hr { border: none; border-top: 1px solid #c8d0da; margin: 8pt 0; }
a { color: #2b6cb0; text-decoration: none; }
strong { color: #0f1720; }
"""

INLINE = re.compile(
    r"(?P<code>`[^`]+`)"
    r"|(?P<strong>\*\*[^*]+\*\*)"
    r"|(?P<em>\*[^*]+\*)"
    r"|(?P<link>\[[^\]]+\]\([^)]+\))"
)


def inline(text: str) -> str:
    out, pos = [], 0
    for m in INLINE.finditer(text):
        out.append(html.escape(text[pos:m.start()]))
        kind = m.lastgroup
        tok = m.group()
        if kind == "code":
            out.append(f"<code>{html.escape(tok[1:-1])}</code>")
        elif kind == "strong":
            out.append(f"<strong>{inline(tok[2:-2])}</strong>")
        elif kind == "em":
            out.append(f"<em>{inline(tok[1:-1])}</em>")
        else:
            label, _, url = tok[1:].partition("](")
            url = url.rstrip(")")
            safe = html.escape(url, quote=True)
            if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) and not url.startswith("#"):
                safe = html.escape(url.split("#")[0].split("?")[0], quote=True)
            out.append(f'<a href="{safe}">{inline(label)}</a>')
        pos = m.end()
    out.append(html.escape(text[pos:]))
    return "".join(out)


def is_sep_row(line: str) -> bool:
    return bool(re.fullmatch(r"\|?[\s:|-]+\|?", line.strip())) and "-" in line


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def convert(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i, n = 0, len(lines)
    while i < n:
        raw = lines[i]
        line = raw.rstrip()
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(buf)) + "</code></pre>")
            continue

        if re.fullmatch(r"-{3,}", stripped):
            out.append("<hr>")
            i += 1
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < n and is_sep_row(lines[i + 1]):
            header = split_row(stripped)
            aligns = []
            for cell in split_row(lines[i + 1]):
                if cell.endswith(":") and cell.startswith(":"):
                    aligns.append("center")
                elif cell.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            th = "".join(
                f'<th style="text-align:{aligns[j] if j < len(aligns) else "left"}">{inline(c)}</th>'
                for j, c in enumerate(header))
            body = "".join(
                "<tr>" + "".join(
                    f'<td style="text-align:{aligns[j] if j < len(aligns) else "left"}">{inline(c)}</td>'
                    for j, c in enumerate(r)) + "</tr>"
                for r in rows)
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>")
            continue

        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + inline(" ".join(buf)) + "</blockquote>")
            continue

        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ul>")
            continue

        if re.match(r"^\d+[.)]\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*\d+[.)]\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+[.)]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ol>")
            continue

        para = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith(("#", "|", ">", "```", "- ", "* ", "-"))
                    or re.match(r"^\d+[.)]\s", nxt) or re.fullmatch(r"-{3,}", nxt)):
                break
            para.append(nxt)
            i += 1
        out.append("<p>" + inline(" ".join(para)) + "</p>")
    return "\n".join(out)


def find_browsers() -> list[Path]:
    """Mọi trình duyệt in PDF được, ưu tiên cái chạy được thật."""
    found = []
    override = os.environ.get("BROWSER_BIN")
    if override and Path(override).exists():
        found.append(Path(override))
    for cand in BROWSER_CANDIDATES:
        p = Path(cand)
        if p.exists() and p not in found:
            found.append(p)
    return found


def to_pdf(md_path: Path, browser: Path, landscape: bool, workdir: Path) -> Path:
    body = convert(md_path.read_text(encoding="utf-8-sig"))
    orientation = "landscape" if landscape else "portrait"
    page = CSS.replace("portrait", orientation) if orientation == "landscape" else CSS
    doc = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8">'
           f'<title>{html.escape(md_path.stem)}</title><style>{page}</style></head>'
           f'<body>{body}</body></html>')
    tmp_html = workdir / f"{md_path.stem}.html"
    tmp_html.write_text(doc, encoding="utf-8")
    out_pdf = md_path.with_suffix(".pdf")
    out_pdf.unlink(missing_ok=True)
    profile = workdir / f"profile_{md_path.stem}"
    cmd = [str(browser), "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run",
           "--no-default-browser-check", "--disable-extensions",
           f"--user-data-dir={profile}", "--no-pdf-header-footer",
           f"--print-to-pdf={out_pdf}", "file:///" + tmp_html.as_posix()]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
    if not out_pdf.exists():
        raise RuntimeError(f"{browser.name} không sinh được PDF "
                           f"(exit {proc.returncode}):\n{(proc.stderr or '').strip()[:400]}")
    return out_pdf


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Markdown → PDF qua Chrome/Edge headless")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--landscape", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true",
                    help="in lỗi của từng trình duyệt thử (dùng khi gỡ lỗi)")
    args = ap.parse_args(argv)
    P.use_utf8_console()

    browsers = find_browsers()
    if not browsers:
        print("❌ Không tìm thấy Chrome/Edge — không xuất PDF được.\n"
              "  Hoặc dùng pandoc: pandoc file.md -o file.pdf -V geometry:margin=1.3cm")
        return 1

    workdir = Path(tempfile.mkdtemp(prefix="day20_pdf_"))
    failed, used = 0, set()
    for md_arg in args.files:
        # must be absolute: Chrome resolves a relative --print-to-pdf against its own cwd,
        # so a relative path silently writes the PDF somewhere else.
        md = Path(md_arg).resolve()
        if not md.exists():
            print(f"⚠ bỏ qua {md_arg}: không tồn tại")
            continue
        last_err = None
        for browser in browsers:
            try:
                pdf = to_pdf(md, browser, args.landscape, workdir)
                used.add(browser.name)
                try:
                    shown = pdf.relative_to(P.REPO)
                except ValueError:
                    shown = pdf
                print(f"✅ {shown}  ({pdf.stat().st_size:,} bytes, in bởi {browser.name})")
                break
            except Exception as exc:                   # noqa: BLE001
                last_err = f"{browser.name}: {exc}"
                if args.verbose:
                    print(f"   ↻ {last_err}")
        else:
            failed += 1
            print(f"❌ {md.name}: {last_err}")
    shutil.rmtree(workdir, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
