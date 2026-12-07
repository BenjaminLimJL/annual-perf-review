# Annual Performance Review Kit

**CLI in:** `--name` + `--id` + `--dept`  
**Pipeline:** grab evidence → **AI drafts the review** → standard PPTX  

Grabber is separate (already done). AI only does the review writing.  
AI is **pluggable** so it can run on any AI system.

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd
```

---

## Why name / id / dept on the CLI?

Those three come **from the CLI on purpose** — that is the easy entry point:

| CLI flag | Why |
|---|---|
| `--name` | Who is being reviewed |
| `--id` | Company key used by the **grabber** |
| `--dept` | Which department **criteria** (skills) to apply |

You do **not** put measurement data on the CLI. Grabber finds it; AI writes the review.

---

## Pipeline

```text
CLI: --name --id --dept
        │
        ├─ criteria/<dept>.json     department skills (ruler)
        ├─ grabber                  actuals / evidence by ID
        ├─ AI review (pluggable)    drafts narrative, rating*, forward plan
        └─ output/*.pptx + *.json
```

\*Rating is an **AI draft** only. Humans calibrate and sign off.

---

## How to use

### 1. Install (personal desktop OK)

```bash
git clone https://github.com/BenjaminLimJL/annual-perf-review.git
cd annual-perf-review
python3 -m pip install -r requirements.txt
```

### 2. Department puts criteria only

Edit `criteria/rnd.json`, `criteria/finance.json`, `criteria/hr.json` (or add more).  
Criteria = what to measure, not the year’s numbers.

```bash
python3 -m src.generate --list-depts
```

### 3. Grabber supplies measurement data

Demo: `people/directory.json`  
Real: swap `src/grab.py` to HRIS / Jira / Git / CSV.

### 4. Run (AI drafts the review)

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --period FY2026
```

Default AI provider is **`mock`** (offline, no API key) so a desktop with no LLM still exercises the AI step.

Outputs in `output/`:

- `David_Chen_E-20001_FY2026.json`
- `David_Chen_FY2026.pptx`

Skip AI (grab + skeleton only):

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --no-ai
```

---

## Run on any AI system

Point the same CLI at whatever model you use.

### A) OpenAI-compatible API  
(OpenAI, Azure OpenAI, Ollama, Groq, vLLM, LM Studio, …)

```bash
export PERF_REVIEW_AI_PROVIDER=openai
export PERF_REVIEW_AI_BASE_URL=https://api.openai.com/v1   # or http://localhost:11434/v1
export PERF_REVIEW_AI_MODEL=gpt-4o-mini
export PERF_REVIEW_AI_API_KEY=sk-...                        # optional for local servers

python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --ai-provider openai
```

### B) Any local AI CLI

```bash
export PERF_REVIEW_AI_PROVIDER=cmd
export PERF_REVIEW_AI_CMD='ollama run llama3'   # or your wrapper script

python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --ai-provider cmd
```

Your command receives the prompt on **stdin** and must print **JSON** (or text containing JSON) for narrative / rating / forward_plan.

### C) Offline mock (default)

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --ai-provider mock
```

No network. Useful on a personal desktop with no agent LLM installed — still runs the AI review step.

| Provider | Env | Use when |
|---|---|---|
| `mock` | (default) | Desktop / CI without a model |
| `openai` | `PERF_REVIEW_AI_*` | Any OpenAI-compatible HTTP API |
| `cmd` | `PERF_REVIEW_AI_CMD` | Any local AI binary / script |

---

## Criteria vs measurement vs AI

| Piece | Owner | Role |
|---|---|---|
| `criteria/*.json` | Department | Skills / measure / target |
| Grabber | Company systems | Actuals + evidence by engineer ID |
| AI review | Pluggable model | Writes narrative, draft rating, forward plan |
| Human | Manager / calibration | Final rating + sign-off |

---

## Layout

```text
annual-perf-review/
├── criteria/                 # department INPUT
├── people/directory.json     # demo grabber data
├── src/
│   ├── generate.py           # CLI
│   ├── grab.py               # measurement lookup
│   ├── ai_review.py          # pluggable AI review
│   ├── review_builder.py
│   └── render_pptx.py
└── output/
```

## License

MIT
