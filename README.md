# Annual Performance Review Kit

You type **name + engineer ID + department** on the CLI.  
The tool **grabs** evidence, **AI drafts** the review, then writes a **standard PPTX**.

## Overall diagram

```text
                         YOU (CLI)
              +---------------------------+
              |  --name  "Full Name"      |
              |  --id    ENGINEER_ID      |
              |  --dept  rnd|finance|hr   |
              +-------------+-------------+
                            |
                            v
              +---------------------------+
              |     src/generate.py       |
              |     (orchestrator)        |
              +--+----------+----------+--+
                 |          |          |
                 v          v          v
   +-------------+  +-------+------+  +------------------+
   |  CRITERIA   |  |   GRABBER    |  |   AI REVIEW      |
   |  (dept)     |  |              |  |   (pluggable)    |
   |             |  | people/      |  |                  |
   | criteria/   |  | directory.json| | mock | openai    |
   |  rnd.json   |  |   or your    |  |      | cmd       |
   |  finance.json| | HRIS/Jira/Git|  |                  |
   |  hr.json    |  |              |  | drafts narrative |
   |             |  | actuals +    |  | rating* + plan  |
   | skills /    |  | evidence     |  |                  |
   | measure /   |  +------+-------+  +--------+---------+
   | target      |         |                   |
   +------+------+         |                   |
          |                |                   |
          +--------+-------+----------+--------+
                   |
                   v
         +-------------------+
         |  review.json      |
         |  (standard schema)|
         +---------+---------+
                   |
                   v
         +-------------------+
         |  render PPTX      |
         |  src/render_pptx  |
         +---------+---------+
                   |
                   v
         +-------------------+
         |  output/          |
         |  <Name>_<Period>  |
         |    .pptx + .json  |
         +---------+---------+
                   |
                   v
         +-------------------+
         |  HUMAN            |
         |  calibrate rating |
         |  + sign-off       |
         +-------------------+

  * AI rating = draft only. Final rating is human-owned.
```

---

## Steps

### Step 1 — Install Python 3.10+

- Windows: https://www.python.org/downloads/ (enable “Add python.exe to PATH”)
- macOS: `brew install python` or python.org installer
- Linux: `sudo apt install python3 python3-pip`

```bash
python3 --version
```

### Step 2 — Clone and install

```bash
git clone https://github.com/BenjaminLimJL/annual-perf-review.git
cd annual-perf-review
python3 -m pip install -r requirements.txt
```

Only dependency: `python-pptx`. AI HTTP uses Python’s standard library (no `openai` package).

### Step 3 — Departments add criteria (skills)

Each department owns one file under `criteria/`:

| File | Dept flag |
|---|---|
| `criteria/rnd.json` | `--dept rnd` |
| `criteria/finance.json` | `--dept finance` |
| `criteria/hr.json` | `--dept hr` |

Edit skills / measure / target there. List them:

```bash
python3 -m src.generate --list-depts
```

### Step 4 — Make people + measurement data available

Demo data is already in `people/directory.json` (fictional people).

| Name | ID | Dept |
|---|---|---|
| David Chen | E-20001 | rnd |
| Sam Ortiz | E-30012 | finance |
| Morgan Blake | E-40007 | hr |

For a real engineer: add them to `people/directory.json`, **or** replace `src/grab.py` with your HRIS/Jira/Git grabber.

### Step 5 — Run from CLI (you type name / id / dept)

Template:

```bash
python3 -m src.generate --name "<FULL_NAME>" --id "<ENGINEER_ID>" --dept "<DEPT>"
```

First try with demo person (no API key; uses offline **mock** AI):

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd
```

Then open:

- `output/David_Chen_FY2026.pptx`
- `output/David_Chen_E-20001_FY2026.json`

`src.generate` is the **program module name**.  
`--name` / `--id` / `--dept` are **your inputs every run** — not hard-coded to David.

### Step 6 — (Optional) Use real OpenAI or any compatible AI

```bash
cp .env.example .env
# edit .env → set PERF_REVIEW_AI_API_KEY=sk-...
```

```bash
PERF_REVIEW_AI_PROVIDER=openai
PERF_REVIEW_AI_BASE_URL=https://api.openai.com/v1
PERF_REVIEW_AI_MODEL=gpt-4o-mini
PERF_REVIEW_AI_API_KEY=sk-your-key-here
```

```bash
python3 -m src.generate --name "Your Engineer" --id E-99999 --dept rnd --ai-provider openai
```

OpenAI code lives in `src/ai_review.py` → class `OpenAICompatibleProvider`  
(`POST {BASE_URL}/chat/completions`).

**Local Ollama on the same PC:**

```bash
export PERF_REVIEW_AI_PROVIDER=openai
export PERF_REVIEW_AI_BASE_URL=http://127.0.0.1:11434/v1
export PERF_REVIEW_AI_MODEL=llama3.2
export PERF_REVIEW_AI_API_KEY=

python3 -m src.generate --name "Your Engineer" --id E-99999 --dept rnd --ai-provider openai
```

**Any local AI CLI:**

```bash
export PERF_REVIEW_AI_PROVIDER=cmd
export PERF_REVIEW_AI_CMD='ollama run llama3.2'
python3 -m src.generate --name "Your Engineer" --id E-99999 --dept rnd --ai-provider cmd
```

### Step 7 — Human calibration

AI output is a **draft**. Manager / calibration sets the final rating and sign-off in the PPTX/JSON.

---

## Quick reference

| Flag | Meaning |
|---|---|
| `--name` | Person you are reviewing (typed by you) |
| `--id` | Company engineer ID for grabber |
| `--dept` | Which `criteria/<dept>.json` to use |
| `--ai-provider mock\|openai\|cmd` | Which AI writes the review |
| `--no-ai` | Skip AI; grab + skeleton only |
| `--period FY2026` | Review period |

| AI provider | Needs |
|---|---|
| `mock` (default) | Nothing |
| `openai` | `.env` / API key or local OpenAI-compatible server |
| `cmd` | `PERF_REVIEW_AI_CMD` |

---

## Who owns what

1. **Department** → `criteria/*.json` (what to measure)  
2. **Grabber** → actuals + evidence by ID  
3. **AI** → drafts narrative / draft rating / forward plan  
4. **Human** → final rating + sign-off  

---

## Layout

```text
annual-perf-review/
├── .env.example
├── criteria/                 # Step 3 — department skills
├── people/directory.json     # Step 4 — demo grab data
├── src/
│   ├── generate.py           # CLI
│   ├── grab.py
│   ├── ai_review.py
│   ├── review_builder.py
│   └── render_pptx.py
└── output/                   # Step 5 — PPTX + JSON
```

## License

MIT
