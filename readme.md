# Clinical Trials Query & Visualization Agent

A deterministic pipeline that uses an LLM to parse natural language queries, pulls real-time trial data from ClinicalTrials.gov, and renders the data into a clean chronological visualization. It includes a simple, light-blue full-stack web UI inspired by modern biopharma designs.


## Features

* **Semantic Router:** uses an LLM to extract clean search keywords from messy user prompts.
* **Waterfall Fallback:** Attempts OpenAI first. If the API fails or hits rate limits, it falls back to Gemini. If both fail, it degrades to local keyword matching to guarantee the app never crashes.
* **Deterministic Aggregator:** All counting and math are handled natively in Python to completely eliminate data hallucinations.
* **Chronological Sorting:** Phase counts are sorted in real clinical timeline order (Early Phase 1 to Phase 4) rather than alphabetical order, with missing data cleanly pushed to the right.
* **Deep Citations:** Extracts the exact `nct_id` and clinical trial titles from the government records, nesting them directly into the structured data package for complete data lineage.
* **Lightweight UI:** A clean, minimal frontend inspired by Cheiron Bio's landing page, built using Tailwind CSS and Chart.js served through a lightweight Flask API bridge.


## Setup & Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt

```



```

2. I removed my .env. But you can configure environment variables by creating a `.env` file in the root directory:
   ```text
   OPENAI_API_KEY=your_openai_key_here
   GEMINI_API_KEY=your_gemini_key_here

```

---

## How to Run

### running the web ui (full stack)

1. Launch the backend Flask server:
```bash
python server.py

```



```
2. Leave that terminal running, then double-click `index.html` in your file finder to open the user interface in your web browser.
3. Enter a prompt such as *"How are Ozempic trials distributed across phases?"* and click **Analyze**.

### Running via the command line
To execute the pipeline directly in your terminal and print out the raw JSON data specification:
```bash
python app.py "Show me a chart of pneumonia trials"

```

---

## Our Code Architecture
* `app.py`: manages the LLM semantic router, data pulling, and the packaging of the JSON output
* `first.py`: custom algorithmic processing layer that groups raw API data by phase, applies chronological sorting, and attaches clinical citations
* `server.py`: uses Flask API server that exposes a `/api/visualize` endpoint to handle frontend requests
* `index.html`: created a simple, modern, light-blue frontend tracking script to render data visually into interactive charts# biopharma_example
