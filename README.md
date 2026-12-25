# Maç Taktik Analisti (Football Match Tactical Analysis Agent)

A prompt-engineered LLM agent that turns football match statistics into a
reliable, data-faithful tactical analysis — delivered through a small web app.

This is a **prompt engineering** project: the value is not a fancy website but
how the prompts were designed, tested and refined so the model stays faithful
to the data (no hallucination), consistent in format, and robust across
different kinds of matches.

## How it works

A two-stage **task-chaining** pipeline:

```
free-form text  --(Stage 1: PARSE)-->  JSON  --(Stage 2: ANALYZE)-->  analysis
```

- **Stage 1 (parse)** turns messy user text into clean JSON.
- **Stage 2 (analyze)** produces the tactical analysis using a prompt built
  with the five-step framework (task, role, data-fidelity rules, fixed output
  format, few-shot refinement).

Robustness:
- **Retry** on transient `503` errors (the agent does not crash).
- **Step-gate**: if parsing fails, the analysis stage is never run on bad input.

## Project layout

| File | Purpose |
|------|---------|
| `config.py` | Model name, API key loading, retry settings |
| `prompts.py` | The two prompts (parse + analyze) |
| `agent.py` | The pipeline: `ask_gemini`, retry, step-gate |
| `app.py` | Flask web interface |
| `templates/index.html`, `static/style.css` | The web page |
| `cli.py` | Command-line runner (quick testing) |
| `tests/test_pipeline.py` | Offline tests (mock the model) |

## Setup

```bash
# 1. create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. install dependencies
pip install -r requirements.txt

# 3. add your API key
cp .env.example .env              # then edit .env and paste your key
```

Get a free key from [Google AI Studio](https://aistudio.google.com).

## Run

```bash
# web app
python app.py                     # open http://127.0.0.1:5000

# or the terminal version
python cli.py

# tests (no key/network needed)
python tests/test_pipeline.py
```

## Example input

```
Bugün Yıldızspor Deniz FK'yı 2-1 yendi. Topu daha çok onlar tuttu (%62),
15 şut çektiler (6 isabet), rakip 7 şut (3 isabet). Kornerde 8-2 öndeydiler.
Goller 23' ve 71' Yıldızspor, 82' Deniz FK. Deniz FK 65'te kırmızı kart gördü.
```
