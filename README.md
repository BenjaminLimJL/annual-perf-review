# Annual Performance Review Kit

**CLI:** `--name` + `--id` + `--dept`  
**Flow:** grab evidence → **AI drafts the review** → standard PPTX  

OpenAI support is built in as plain HTTP (`src/ai_review.py` → `OpenAICompatibleProvider`).  
There is **no** `openai` pip package — it calls `/v1/chat/completions` with Python’s stdlib so it also works with Ollama, LM Studio, Azure, Groq, etc.

---

## Brand new laptop / PC (start here)

### 0) Install Python 3.10+

- Windows: https://www.python.org/downloads/ (tick “Add python.exe to PATH”)
- macOS: `brew install python` or python.org installer
- Linux: `sudo apt install python3 python3-pip` (or your distro equivalent)

Check:

```bash
python3 --version
```

### 1) Get the repo

```bash
git clone https://github.com/BenjaminLimJL/annual-perf-review.git
cd annual-perf-review
python3 -m pip install -r requirements.txt
```

(`requirements.txt` only needs `python-pptx`. AI HTTP uses the standard library.)

### 2) You type name / id / dept on the CLI

Nothing is hard-coded to one person. **You key them in every run:**

```bash
python3 -m src.generate --name "<FULL_NAME>" --id "<ENGINEER_ID>" --dept "<DEPT>"
```

| You type | Example values in the demo directory |
|---|---|
| `--name` | whoever you are reviewing |
| `--id` | their company engineer ID |
| `--dept` | `rnd` / `finance` / `hr` (must match `criteria/<dept>.json`) |

`src.generate` is only the **program name** (the Python module). It means “run the tool”, not “pre-generate David Chen”.

**Demo people** (already in `people/directory.json` so first try works):

| Name | ID | Dept |
|---|---|---|
| David Chen | E-20001 | rnd |
| Sam Ortiz | E-30012 | finance |
| Morgan Blake | E-40007 | hr |

### 2A) First run — no API key (mock AI)

```bash
# Replace these three values with any person you have in the grabber/directory
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd
```

Then open `output/<Name>_FY2026.pptx`.

For your own engineer later: put them in `people/directory.json` (or your real grabber), then:

```bash
python3 -m src.generate --name "Your Engineer" --id E-99999 --dept rnd
```

### 2B) Real OpenAI (same CLI — only AI backend changes)

```bash
cp .env.example .env
# edit .env — set PERF_REVIEW_AI_API_KEY=sk-...
```

```bash
PERF_REVIEW_AI_PROVIDER=openai
PERF_REVIEW_AI_BASE_URL=https://api.openai.com/v1
PERF_REVIEW_AI_MODEL=gpt-4o-mini
PERF_REVIEW_AI_API_KEY=sk-your-key-here
```

```bash
# Still YOU type name / id / dept — OpenAI only writes the review text
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --ai-provider openai
```

Or export in the shell instead of `.env`:

```bash
# Windows PowerShell
$env:PERF_REVIEW_AI_PROVIDER="openai"
$env:PERF_REVIEW_AI_API_KEY="sk-..."
python -m src.generate --name "Your Engineer" --id E-99999 --dept rnd --ai-provider openai

# macOS / Linux
export PERF_REVIEW_AI_PROVIDER=openai
export PERF_REVIEW_AI_API_KEY=sk-...
python3 -m src.generate --name "Your Engineer" --id E-99999 --dept rnd --ai-provider openai
```

OpenAI code: `src/ai_review.py` → class **`OpenAICompatibleProvider`**.

### 2C) Local model on the same PC (Ollama)

```bash
export PERF_REVIEW_AI_PROVIDER=openai
export PERF_REVIEW_AI_BASE_URL=http://127.0.0.1:11434/v1
export PERF_REVIEW_AI_MODEL=llama3.2
export PERF_REVIEW_AI_API_KEY=

python3 -m src.generate --name "Your Engineer" --id E-99999 --dept rnd --ai-provider openai
```

---

## Why `--name` `--id` `--dept`?

They come **from the CLI** on purpose:

| Flag | Meaning |
|---|---|
| `--name` | Who |
| `--id` | Company ID for **grabber** |
| `--dept` | Which `criteria/<dept>.json` skills to use |

Measurement data is **not** typed on the CLI — grabber finds it; AI writes the review.

---

## AI providers

| Provider | Needs | Command bit |
|---|---|---|
| `mock` | Nothing | default / `--ai-provider mock` |
| `openai` | API key or local OpenAI-compatible server | `--ai-provider openai` + `.env` |
| `cmd` | Any local AI CLI | `PERF_REVIEW_AI_CMD=...` + `--ai-provider cmd` |

Skip AI entirely (still pass name / id / dept on the CLI):

```bash
python3 -m src.generate --name "Your Engineer" --id E-99999 --dept rnd --no-ai
```

---

## Department criteria vs measurement

1. **Department** edits `criteria/*.json` only (skills / measure / target).  
2. **Grabber** (`people/directory.json` demo, or your HRIS/Jira in `src/grab.py`) supplies actuals by ID.  
3. **AI** drafts narrative, draft rating, forward plan.  
4. **Human** calibrates final rating.

```bash
python3 -m src.generate --list-depts
```

---

## Layout

```text
annual-perf-review/
├── .env.example          # copy to .env for OpenAI / Ollama
├── criteria/             # department skills
├── people/directory.json # demo grab data
├── src/
│   ├── generate.py       # CLI (+ loads .env)
│   ├── grab.py
│   ├── ai_review.py      # OpenAICompatibleProvider / cmd / mock
│   ├── review_builder.py
│   └── render_pptx.py
└── output/
```

## License

MIT
