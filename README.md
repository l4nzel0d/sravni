# Sravni.ru Insurance Data Scraper

This project is a Python-based automation tool designed to scrape mortgage insurance rate data from the website sravni.ru. It runs a series of queries for different ages and genders, processes the results, and generates summary tables in both CSV and XLSX formats.

It was made to help my dad not waste time on doing excruciatingly monotonous work.

## ✨ Features

- **Automated Scraping:** Uses Playwright to automate the process of filling out the insurance form and retrieving data.
- **Multi-Stage Pipeline:** The process is broken down into distinct, runnable components for scraping, aggregation, and table generation.
- **Resilient Orchestration:** The scraper orchestrator can be interrupted and resumed, and will automatically retry failed requests up to 3 times.
- **Structured Output:** Generates raw JSON results, aggregated JSON data, and final summary tables in CSV and XLSX formats.
- **Configurable:** Easily configurable through constants in the source code and command-line arguments.

## 📂 Project Structure

```
sravni/
├── quote_requests/         # Input: Contains all QuoteRequest JSON files.
├── output/
│   ├── quote_results/      # Intermediate: Raw JSON results from the scraper.
│   ├── aggregated_data/    # Intermediate: Aggregated JSON data, ready for table creation.
│   └── tables/             # Final Output: The generated CSV and XLSX tables.
├── scripts/
│   ├── generate_quote_requests.py  # Script to create the initial request files.
│   └── run_pipeline.py             # Main script to run the entire pipeline.
├── src/
│   ├── __init__.py
│   ├── request_orchestrator.py     # The RequestOrchestrator component.
│   ├── scraper.py          # The Scraper component.
│   ├── aggregator.py       # The Aggregator component.
│   └── table_creator.py    # The TableCreator component.
│   └── models.py           # Defines the data structures (QuoteRequest, QuoteOffer).
├── tests/
│   └── test_scraper.py     # A test for the Scraper component.
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Setup

1.  **Create a Python virtual environment:**
    ```sh
    python3 -m venv .venv
    ```

2.  **Activate the virtual environment:**
    ```sh
    source .venv/bin/activate
    ```
    *(Note: After activation, you can use `python` instead of `.venv/bin/python` for subsequent commands)*

3.  **Install the required dependencies:**
    ```sh
    .venv/bin/pip install -r requirements.txt
    ```

4.  **Install Playwright browsers:**
    The scraper uses Chromium. This command will download the necessary browser binary.
    ```sh
    .venv/bin/playwright install chromium
    ```

## ▶️ Usage

All commands should be run from the project root directory.

### 🚀 Running the Full Pipeline

This is the recommended way to run the project. It will execute all steps in the correct order.

```sh
.venv/bin/python scripts/run_pipeline.py
```

To watch the browser during the scraping phase, use the `--headed` flag:
```sh
.venv/bin/python scripts/run_pipeline.py --headed
```

### 🧩 Running Individual Components

You can also run each component of the pipeline individually. This is useful for debugging or re-running a specific step.

1.  **Generate Quote Requests:**
    (Only needs to be run once, or if you want to regenerate the request files)
    ```sh
    .venv/bin/python scripts/generate_quote_requests.py
    ```

2.  **Run the Orchestrator (Scraping):**
    (This will automatically find and process requests that don't have a result yet)
    ```sh
    .venv/bin/python -m src.orchestrator
    ```

3.  **Run the Aggregator:**
    (Processes the raw results into a structured format)
    ```sh
    .venv/bin/python -m src.aggregator
    ```

4.  **Run the Table Creator:**
    (Generates the final CSV and XLSX files)
    ```sh
    .venv/bin/python -m src.table_creator
    ```

## 🏗️ Architecture Overview

The project is designed as a decoupled, multi-stage pipeline:

1.  **Request Generation:** A script generates all the necessary `QuoteRequest` files.
2.  **Orchestration & Scraping:** The `RequestOrchestrator` manages the scraping process, calling a stateless `Scraper` for each request. It is resilient and can be resumed.
3.  **Aggregation:** The `Aggregator` processes all the raw results, finds all unique companies, and creates two structured JSON files (one per gender) that are optimized for table generation.
4.  **Table Creation:** The `TableCreator` reads the aggregated files and produces the final, human-readable CSV and XLSX spreadsheets.
