# Annual Performance Review Kit

Turn **department criteria** + **engineer identity** into one **standard performance-review PPTX**.

**No LLM / agent is required.** This is a normal Python CLI. It runs on a personal desktop, laptop, or server with Python 3. It can sit next to any AI later if you want help drafting text — but the tool itself does not call OpenAI, Cursor, or any model.

---

## Mental model (ask these steps)

1. **What does this department evaluate?**  
   → Department writes `criteria/<dept>.json` (skills, measure, target).  
   *Example: RnD = technical delivery; Finance = financial accuracy; HR = people partnering.*

2. **Where do the actual numbers / evidence come from?**  
   → **Not** from criteria. A **grabber** looks them up by **NAME + ENGINEER ID**  
   (demo: `people/directory.json`; real: HRIS / Jira / Git / CSV / your API).

3. **What does the user type?**  
   → Name, company engineer ID, department, period.

4. **What comes out?**  
   → Same PPT template for every department + a JSON copy under `output/`.

5. **Who sets the final rating?**  
   → Humans (manager / calibration). The tool fills evidence; it does not finalize the score.

```text
Department criteria          Grabber (by NAME + ID)
criteria/rnd.json    +       people/directory.json (demo)
skills / targets             actuals / evidence
              \             /
               v           v
            build review.json
                    |
                    v
            standard PPTX in output/
```

---

## How to use on a personal desktop (no agent LLM)

### Prerequisites

- Python 3.10+  
- Internet once to `pip install` (or install `python-pptx` offline)

No Cursor, no ChatGPT, no API key.

### Install

```bash
git clone https://github.com/BenjaminLimJL/annual-perf-review.git
cd annual-perf-review
python3 -m pip install -r requirements.txt
```

### Step A — Departments put in criteria only

Each department owns one file:

| File | Department | Example skill |
|---|---|---|
| `criteria/rnd.json` | RnD | Technical delivery & craft |
| `criteria/finance.json` | Finance | Financial accuracy & controls |
| `criteria/hr.json` | HR | People partnering & employee experience |

Edit or add files (copy an existing one). Criteria = **ruler** (what/how to measure), not the year’s results.

List them:

```bash
python3 -m src.generate --list-depts
```

### Step B — Make measurement data findable

**Demo (works out of the box):** people + actuals live in `people/directory.json`, keyed by `employee_id`.

**Your company / desktop:** either

- keep filling `people/directory.json` (CSV import, manual, spreadsheet export), or  
- replace the grabber in `src/grab.py` to call your real systems.

Criteria never stores “David shipped 14/15” — that belongs in the grabber / people data.

### Step C — Run for one engineer

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --period FY2026
```

Outputs:

- `output/David_Chen_E-20001_FY2026.json`  
- `output/David_Chen_FY2026.pptx`  

More demos:

```bash
python3 -m src.generate --name "Sam Ortiz" --id E-30012 --dept finance
python3 -m src.generate --name "Morgan Blake" --id E-40007 --dept hr
```

Open the `.pptx` in PowerPoint / LibreOffice / Google Slides. Done.

---

## Can this run with any AI?

| Layer | Needs AI? | Notes |
|---|---|---|
| CLI grab + PPT generate | **No** | Pure Python; works on any desktop |
| Optional: draft narrative text | Optional | ChatGPT / Claude / local LLM / Cursor can help edit JSON |
| Optional: smarter grabber | Optional | An agent can help build connectors; runtime still need not call an LLM |

So:

- **Personal desktop, no agent:** use Steps A–C above. Fully usable.  
- **With any AI:** use AI only as a helper (write criteria, fill directory, polish narrative). The kit stays the same.

There is no lock-in to one AI vendor.

---

## Criteria vs measurement (again)

| | Criteria (`criteria/*.json`) | Measurement (grabber / `people/`) |
|---|---|---|
| Who | Department | Company systems / HR / ops / demo file |
| What | Skill, measure, target, weight | Actual, status, evidence URL, accomplishments |
| When | Set once per cycle (or reused) | Pulled per engineer at generate time |

---

## Advanced

Legacy folder package (`json` / `script` / `script_src`):

```bash
python3 -m src.generate --package examples/demo-engineer -o output/
```

Dry-run:

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --dry-run
```

---

## Layout

```text
annual-perf-review/
├── criteria/              # department INPUT (skills / rulers)
├── people/directory.json  # demo measurement source (by engineer ID)
├── schema/
├── src/
│   ├── generate.py        # CLI
│   ├── grab.py            # find measurement data
│   ├── review_builder.py
│   └── render_pptx.py
├── examples/              # optional legacy packages
└── output/                # JSON + PPTX
```

## License

MIT — use freely for any organization.
