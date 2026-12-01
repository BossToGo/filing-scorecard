# Business plan

Edit the section files in `sections/`, never `business-plan.md` itself. Then, from the repository root:

1. **Assemble:** `python -I docs/business-plan/assemble.py` rebuilds `business-plan.md` (no extra package needed).
2. **PDF, once per laptop:** create a small environment for the PDF step, separate from the app's:
   - Windows: `py -3.12 -m venv docs\business-plan\.venv` then
     `docs\business-plan\.venv\Scripts\python -m pip install -r docs\business-plan\requirements-pdf.txt`
   - Mac: `python3 -m venv docs/business-plan/.venv` then
     `docs/business-plan/.venv/bin/python -m pip install -r docs/business-plan/requirements-pdf.txt`
3. **PDF:** `docs\business-plan\.venv\Scripts\python -I docs\business-plan\build_pdf.py` (Mac:
   `docs/business-plan/.venv/bin/python -I docs/business-plan/build_pdf.py`) writes `business-plan.pdf` here. It
   needs Edge or Chrome installed (or `PDF_BROWSER` set to one of them).

**Page settings** (in `build_pdf.py`): A4, 2.5 cm margins, Calibri 11 pt for all text, tables included, line
spacing 1.25, 6 pt after paragraphs; the references and the annex start on a new page. The body (summary to the end
of Next steps) must fit in 12 pages (SPEC §17); open the PDF and check on which page "References" starts.
