# Epidemic Early Warning Bulletin Generator

A Streamlit-based epidemic surveillance dashboard for monitoring weekly case counts, flagging anomalies, generating AI-assisted advisories, and exporting bulletin reports.

## Features

- Upload CSV surveillance data with weekly district-level counts
- Detect anomalies per district using baseline-based thresholds
- View outbreak signals with Plotly charts and summary cards
- Generate AI-style advisory text and executive summaries
- Export bulletin documents as `.docx`
- Run from a local Streamlit app

## Project Files

- `app.py` - Streamlit dashboard
- `anomaly_detector.py` - anomaly detection and probability scoring
- `llm_advisor.py` - Ollama-powered advisory generation
- `bulletin_generator.py` - DOCX bulletin builder
- `requirements.txt` - Python dependencies
- `surveillance_ready.csv` - sample surveillance dataset

## Requirements

- Python 3.10+ recommended
- A working virtual environment is recommended
- Ollama installed locally if you want AI-generated advisories
- The `llama3.2` model pulled in Ollama

## Install

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If you plan to use the AI advisory features, make sure Ollama is running and the model is available:

```powershell
ollama pull llama3.2
ollama serve
```

## Run

```powershell
python -m streamlit run app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

## Output

The app can generate:

- `anomaly_results.csv` - flagged surveillance output
- `bulletin_week_<n>.docx` - weekly bulletin document

## Notes

- If Ollama is unavailable, the app falls back to a default advisory response.
- The sample dataset bundled with the repository is `surveillance_ready.csv`.
