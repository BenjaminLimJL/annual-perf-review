# Annual Performance Review Kit

Generic toolkit that turns **department input** into one **standard performance-review PPTX**.

Any company / department can plug in. The core never assumes Jira, GitHub, Altera, or any other vendor — those live only in your `script_src`.

## How it works

```text
Department input package
  ├── manifest.json     # points at json / script / script_src
  ├── review.json       # canonical review data (schema-aligned)
  ├── run.sh            # script: refresh json before render
  └── scripts/...       # script_src: your connector (edit this)
           │
           ▼
   python3 -m src.generate <package> -o output/
           │
           ▼
   output/<Name>_<Period>.pptx
```

| Input | Role |
|---|---|
| **json** | Review content matching `schema/review.schema.json` |
| **script** | Entrypoint that refreshes `json` (shell, Make, Python, …) |
| **script_src** | The connector source departments customize (Jira, Git, CSV, Sheets, …) |

AI / humans can fill `review.json`. This repo standardizes **structure + PPT output**.

## Quick start

```bash
git clone https://github.com/BenjaminLimJL/annual-perf-review.git
cd annual-perf-review
python3 -m pip install -r requirements.txt

# Run the demo package (runs script → writes review.json → renders PPTX)
python3 -m src.generate examples/demo-engineer -o output/
```

Open the file under `output/` (e.g. `Alex_Rivera_FY2026.pptx`).

Skip the refresh script and render existing JSON only:

```bash
python3 -m src.generate examples/demo-engineer -o output/ --skip-script
```

Dry-run (resolve paths, do not write PPTX):

```bash
python3 -m src.generate examples/demo-engineer --dry-run
```

## Department input package

Copy the example and edit:

```bash
cp -r examples/demo-engineer examples/my-team-engineer
```

### `manifest.json`

```json
{
  "name": "my-team-engineer",
  "json": "review.json",
  "script": "run.sh",
  "script_src": "scripts/fetch_evidence.py",
  "period": "FY2026"
}
```

Paths are relative to the package folder.

### `script_src` — plug any system

Edit `scripts/fetch_evidence.py` (or replace with your language).  
Implement `collect_evidence()` to pull from:

- ticketing (Jira, Linear, Azure DevOps, …)
- source control (GitHub, GitLab, Gerrit, …)
- docs (Confluence, Notion, Google Docs, …)
- spreadsheets / CSV exports
- HRIS goal systems

**Contract:** write a `review.json` that matches `schema/review.schema.json`.

### `script` — how to refresh

`run.sh` is the default entrypoint. Point `manifest.script` at whatever your org already uses.

### `json` — hand-edit or AI-draft

You can skip connectors entirely: hand-write or AI-draft `review.json`, set `"script": null` (or use `--skip-script`), and generate.

## Review schema (what goes in the PPT)

1. **Identity** — name, role, level, department, manager, period  
2. **KPIs** — objective, measure, target, actual, status, weight, evidence  
3. **Narrative** — went well, opportunity/challenge, what good looks like next, accomplishments, impact, collaboration, ownership  
4. **Rating** — overall / goal / behavior (human-owned), peer summary, recommendation, calibration notes  
5. **Forward plan + sign-off**

See `schema/review.schema.json` and `examples/demo-engineer/review.json` (created when you run the demo script).

## Design principles

1. **Normalize to JSON** — connectors may differ; the review document does not  
2. **Config over core code** — departments change `script_src`, not the renderer  
3. **Evidence links encouraged** — put URLs in KPI `evidence` fields  
4. **Humans own ratings** — generator fills the slide; calibration decides the number  
5. **PPT is one adapter** — same JSON can later feed Doc/PDF/HRIS export

## Layout

```text
annual-perf-review/
├── README.md
├── requirements.txt
├── schema/review.schema.json
├── src/
│   ├── generate.py      # CLI
│   └── render_pptx.py   # standard 6-slide deck
├── examples/
│   └── demo-engineer/   # sample json + script + script_src
└── output/              # generated PPTX lands here
```

## License

MIT — use freely for any organization.
