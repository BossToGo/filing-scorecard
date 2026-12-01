"""Print business-plan.md to PDF (S20). Run from the repository root, after assemble.py:

    docs/business-plan/.venv/Scripts/python -I docs/business-plan/build_pdf.py      (Windows)
    docs/business-plan/.venv/bin/python -I docs/business-plan/build_pdf.py          (Mac)

Page settings (decided by Emma on 29 November 2026): A4, 2.5 cm margins, Calibri 11 pt for all text (tables
included), line spacing 1.25, 6 pt after paragraphs; the references and the annex each start on a new page.
Screenshots (30 November 2026): Figure 1 at 60% of the text width, Figure 2 at 60%, Figure 3 at 75%, each on the
same page as its caption. Tables may continue on the next page, never inside a row, with their header row repeated,
so no page is left half empty (Igor's proposal on 30 November, for Emma).
Markdown is turned into HTML with the `markdown` package (requirements-pdf.txt), then Edge or Chrome prints it
headless. The output is business-plan.pdf next to this file, or the path given with --out.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "business-plan.md"

CSS = """
@page { size: A4; margin: 2.5cm; }
body { font-family: Calibri, Carlito, sans-serif; font-size: 11pt; line-height: 1.25; color: #000; }
p, li { margin: 0 0 6pt 0; }
p, li { overflow-wrap: break-word; }
ul, ol { margin: 0 0 6pt 0; padding-left: 1.4em; }
h1 { font-size: 20pt; margin: 0 0 12pt 0; }
h2 { font-size: 15pt; margin: 14pt 0 6pt 0; break-after: avoid; }
h3 { font-size: 12pt; margin: 10pt 0 4pt 0; break-after: avoid; }
h2.newpage { break-before: page; }
table { border-collapse: collapse; width: 100%; margin: 0 0 8pt 0; font-size: 11pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th, td { border: 0.5pt solid #888; padding: 3pt 5pt; vertical-align: top; text-align: left; }
blockquote { margin: 0 0 6pt 1.2em; }
.figure { break-inside: avoid; }
img { max-width: 100%; display: block; margin: 0 auto; }
img[src$="D1-valuation-ko.png"] { max-width: 60%; }
img[src$="D2-radar-ko.png"] { max-width: 60%; }
img[src$="D3-open-check-sources.png"] { max-width: 75%; }
"""

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


def html_page(text: str) -> str:
    body = markdown.markdown(text, extensions=["tables", "sane_lists"])
    body = body.replace("<h2>References</h2>", '<h2 class="newpage">References</h2>', 1)
    body = re.sub(r"<h2>Annex:", '<h2 class="newpage">Annex:', body, count=1)
    # An image and its "Figure n." caption stay on the same page
    body = re.sub(r"(<p><img [^>]*></p>\s*<p><em>Figure \d+\..*?</p>)", r'<div class="figure">\1</div>', body,
                  flags=re.DOTALL)
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Filing Scorecard: business plan"
            f"</title><style>{CSS}</style></head><body>{body}</body></html>")


def browser() -> str:
    for path in [os.environ.get("PDF_BROWSER", "")] + BROWSERS:
        if path and Path(path).exists():
            return path
    for name in ("msedge", "google-chrome", "chromium", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    sys.exit("No Edge or Chrome found: install one, or set PDF_BROWSER to its path.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=HERE / "business-plan.pdf")
    out = parser.parse_args().out.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "business-plan.html"
        page.write_text(html_page(SOURCE.read_text(encoding="utf-8")), encoding="utf-8")
        # Images in the Markdown are relative to this folder, so the page is given this folder as its base
        page.write_text(page.read_text(encoding="utf-8").replace("<head>", f"<head><base href='{HERE.as_uri()}/'>", 1),
                        encoding="utf-8")
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", page.as_uri()], check=True, capture_output=True)
    if not out.exists():
        sys.exit("The browser did not write the PDF.")
    print(f"{out.name}: {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
