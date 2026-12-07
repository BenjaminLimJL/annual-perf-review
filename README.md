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

### 2A) Run immediately (no API key)

Default AI provider is **`mock`** (offline). Good for first try on a new PC:

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd
```

Open:

- `output/David_Chen_FY2026.pptx`
- `output/David_Chen_E-20001_FY2026.json`

### 2B) Run with real OpenAI (or any compatible API)

```bash
cp .env.example .env
# edit .env — set PERF_REVIEW_AI_API_KEY=sk-...
```

`.env.example` looks like:

```bash
PERF_REVIEW_AI_PROVIDER=openai
PERF_REVIEW_AI_BASE_URL=https://api.openai.com/v1
PERF_REVIEW_AI_MODEL=gpt-4o-mini
PERF_REVIEW_AI_API_KEY=sk-your-key-here
```

Then:

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --ai-provider openai
```

Or export in the shell instead of `.env`:

```bash
# Windows PowerShell
$env:PERF_REVIEW_AI_PROVIDER="openai"
$env:PERF_REVIEW_AI_API_KEY="sk-..."
python -m src.generate --name "David Chen" --id E-20001 --dept rnd --ai-provider openai

# macOS / Linux
export PERF_REVIEW_AI_PROVIDER=openai
export PERF_REVIEW_AI_API_KEY=sk-...
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --ai-provider openai
```

Where is the OpenAI code? → `src/ai_review.py` class **`OpenAICompatibleProvider`**  
(POST `{BASE_URL}/chat/completions` with your key/model).

### 2C) Local model on the same PC (Ollama example)

```bash
# install Ollama, then: ollama pull llama3.2
export PERF_REVIEW_AI_PROVIDER=openai
export PERF_REVIEW_AI_BASE_URL=http://127.0.0.1:11434/v1
export PERF_REVIEW_AI_MODEL=llama3.2
export PERF_REVIEW_AI_API_KEY=

python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --ai-provider openai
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

Skip AI entirely:

```bash
python3 -m src.generate --name "David Chen" --id E-20001 --dept rnd --no-ai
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
