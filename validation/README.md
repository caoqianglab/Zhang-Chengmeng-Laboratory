# Verification and replication

The Windows 1.6.0 release was exercised with Chrome and Microsoft Edge. The Python test suite comprises 253 checks. The two browsers produced matching outputs across 40 calculator tables. Interface checks covered study creation, source decisions, import, coding, analysis, report selection, reopening protected projects and withdrawal of evidence used in follow-up requests.

The demand calculator is checked against an independent enumeration of possible tables. Additional tests cover censored percentages, an unknown or zero demand denominator, whether the reported total is independent of rounding, inconsistent inputs, an order reversal and results that become indeterminate. Browser checks verify draft findings and downloaded summaries at four viewport widths.

## Evidence that can be inspected

- The [Canada study](canada/README.md) relates 304 published table cells to the exported data. Independent calculations check 138 numerical entries, including plotted intervals, table values and report outputs. [Comparison file](canada/numeric-check.csv) · [Verification summary](canada/verified.json).
- The [Norwegian TransNor tables](norway/README.md) exercise row labels and grouped headers. The [Italian SPoT tables](public/README.md) exercise multiple grids and inherited headings. Each directory contains a table extract with its own attribution.
- The [synthetic exercises](../examples/README.md) cover inputs that require paired observations, independent study-level effects or qualitative excerpts. They remain separate from the published aggregate examples.

## Reproduce the checks

Use the [source distribution](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.6.0/ZCL-1.6.0-Source.zip) in a working copy. After installing its requirements under Python 3.11, run the following commands from the project directory.

```powershell
$env:PYTHONPATH = Join-Path $pwd 'app'
& build/venv/Scripts/python.exe -B -m unittest discover -s tests -v
& build/venv/Scripts/python.exe -B examples/verify.py
& build/venv/Scripts/python.exe -B tests/verify_canada.py
```

The study verifier regenerates `verified.json` and `numeric-check.csv`. The statistical reference calculations use the source table extracts and exported results. They run independently of the workbench modules.

For browser checks use Node.js, Playwright and an installed browser. Start the local application with `& build/venv/Scripts/python.exe -B app/main.py --dev --no-browser --port 49342`. In a second PowerShell session in the same directory, choose `msedge` or `chrome`.

```powershell
$env:CHANNEL = 'msedge'
$url = 'http://127.0.0.1:49342/'
node tests/paired.cjs $url
node tests/return-report.cjs $url
node tests/workflow.cjs $url
node tests/toolkit.cjs $url
node tests/session-patch.cjs $url
node tests/model-memory.cjs $url
node tests/memory-121.cjs $url
& build/venv/Scripts/python.exe -B build/stop.py 49342
```

Model tests here use temporary local endpoints or simulated returns. No provider credential is required. The checks address the handling of messages, attachments and saved preferences. Human review remains essential for interpretation.

