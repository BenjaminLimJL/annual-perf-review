# Annual Performance Review Kit

Easy flow: put in **NAME** + **ENGINEER ID** + **department**, and the tool **grabs** evidence then writes a **standard PPTX**.

Each department owns its **criteria** (skills / measures). RnD, Finance, and HR ship as examples — add more by dropping a JSON file.

## Easy use (what you want)

```bash
git clone https://github.com/BenjaminLimJL/annual-perf-review.git
cd annual-perf-review
python3 -m pip install -r requirements.txt

# List department criteria
python3 -m src.generate --list-depts

# Grab + generate for one engineer
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --period FY2026
```

Outputs land in `output/`:

- `David_Chen_E-20001_FY2026.json` — filled review data  
- `David_Chen_FY2026.pptx` — standard template  

Other demo people:

```bash
python3 -m src.generate --name "Sam Ortiz" --id E-30012 --dept finance
python3 -m src.generate --name "Morgan Blake" --id E-40007 --dept hr
```

## How it works

```text
--name + --id + --dept
        │
        ├─ load criteria/<dept>.json     ← department skills / measures
        ├─ grab person by ID (+ name check)
        │     default: people/directory.json
        │     swap: real HRIS / Jira / Git grabber
        ├─ build review.json from criteria + evidence
        └─ render standard PPTX
```

| Piece | Who owns it | Purpose |
|---|---|---|
| **criteria/\*.json** | Each department | Skills to evaluate (RnD ≠ Finance ≠ HR) |
| **people/directory.json** | Company / demo | Lookup by engineer ID (replace with live grabber) |
| **src/generate.py** | Core | Easy CLI |
| **src/render_pptx.py** | Core | Same PPT layout for everyone |

## Department criteria (the real “input”)

Criteria are **not** free-form essays. Each department defines skills:

| File | Department | Example skill |
|---|---|---|
| `criteria/rnd.json` | RnD | Technical delivery & craft |
| `criteria/finance.json` | Finance | Financial accuracy & controls |
| `criteria/hr.json` | HR | People partnering & employee experience |

Add another department:

```bash
cp criteria/rnd.json criteria/sales.json
# edit department_id, department_name, skills[]
```

Skill fields: `id`, `label`, `measure`, `target`, `weight`, `what_good_looks_like`.

## People directory / grabber

Demo directory: `people/directory.json` (keyed by `employee_id`).

To go live at your company:

1. Keep using the same CLI (`--name --id --dept`)
2. Replace `DirectoryGrabber` in `src/grab.py` with your HRIS/Jira/Git implementation  
3. Return the same shape: identity fields + `skills[<skill_id>] = {actual, status, evidence, ...}`

Name is verified against the directory so ID typos fail loudly.

## What is standardized vs what varies

**Same for all departments (PPT template):** identity, KPI table, narrative, rating, forward plan, sign-off.

**Varies by department (criteria):** which skills / measures / targets appear in the KPI rows.

**Varies by person (grab):** actuals, evidence links, accomplishments.

Ratings stay **human** (calibration). Grab fills evidence; it does not finalize the score.

## Advanced: legacy package mode

Still supported if a team prefers a folder with `json` / `script` / `script_src`:

```bash
python3 -m src.generate --package examples/demo-engineer -o output/
```

## Layout

```text
annual-perf-review/
├── criteria/           # department skills (INPUT)
│   ├── rnd.json
│   ├── finance.json
│   └── hr.json
├── people/
│   └── directory.json  # demo ID → person + evidence
├── schema/
├── src/
│   ├── generate.py     # CLI: --name --id --dept
│   ├── grab.py         # person lookup
│   ├── review_builder.py
│   └── render_pptx.py
├── examples/           # optional legacy packages
└── output/             # generated JSON + PPTX
```

## License

MIT — use freely for any organization.
