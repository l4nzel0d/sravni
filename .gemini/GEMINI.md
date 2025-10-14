# Project: Sravni.ru Insurance Data Scraping

## Objective

The main goal of this project is to automate the process of collecting insurance rate data from the website sravni.ru.

## Manual Workflow to be Automated

1.  Navigate to the mortgage insurance page: `https://www.sravni.ru/strahovanie-ipoteki/`
2.  Fill in the form with the following parameters:
    -   **Action:** "купить полис" (Buy policy)
    -   **Property Type:** "Квартира" (Apartment)
    -   **Mortgage Bank:** "Сбербанк" (Sberbank)
    -   **Mortgage Balance:** 10,000,000
    -   **Insurance Type:** "Жизнь и здоровье" (Life and health)
    -   **Date of Birth:** Variable, to simulate ages from 19 to 65.
    -   **Gender:** "Мужской" (Male) and "Женский" (Female).
3.  Click the "показать цены" (Show prices) button.
4.  This redirects to a results page (e.g., `https://www.sravni.ru/strahovanie-ipoteki/propositions/?searchId=...`).
5.  The results page contains a list of insurance offers with their prices (e.g., "Россгосстрах": 11000, "АльфаСтрахование": 10700).

---

## System Architecture

The automation is designed as a multi-stage pipeline with four main components, ensuring the system is decoupled, testable, and robust.

### Python Virtual Environment

This project uses a Python virtual environment located in the `.venv` directory. To ensure you are using the correct dependencies and interpreter, you should use the executables from this environment.

-   **Python interpreter:** `.venv/bin/python3`
-   **Pip package manager:** `.venv/bin/pip`

For example, to run a script, use `.venv/bin/python3 your_script.py` instead of `python your_script.py`.

When adding libraries:

1.  Run `.venv/bin/pip install {library_name}` to install dependency in venv
2.  Update requirements by using `.venv/bin/pip freeze > requirements.txt`

### Data Models (`src/models.py`)

-   **`QuoteRequest`**: Represents the input parameters for a single insurance query (age, gender, etc.).
-   **`QuoteOffer`**: Represents a single insurance offer received (company name, price), linked to the original `QuoteRequest`.

### 1. `RequestOrchestrator`

-   **Responsibility:** Manages the entire scraping workflow.
-   **Workflow:**
    1.  Reads quote request files from the `quote_requests/` directory.
    2.  For each request, it instantiates and calls the `Scraper`.
    3.  Saves the list of `QuoteOffer` objects returned by the scraper to a corresponding JSON file in the `output/raw_results/` directory.

### 2. `Scraper` (`src/scraper.py`)

-   **Responsibility:** A pure data retrieval component.
-   **Input:** A single `QuoteRequest` object.
-   **Output:** A list of `QuoteOffer` objects.
-   **Implementation Detail:** Uses Playwright to interact with the website. It does not perform any file I/O.

### 3. `Aggregator` (`src/aggregator.py`)

-   **Responsibility:** Processes the raw scraped data and prepares it for the final report generator.
-   **Workflow:**
    1.  Reads all the individual result files from `output/raw_results/`.
    2.  Groups all offers by gender.
    3.  Creates two aggregated files: `male_offers.json` and `female_offers.json` in the `output/aggregated_data/` directory.

### 4. `TableCreator` (`src/csv_generator.py`)

-   **Responsibility:** Generates the final user-facing spreadsheets.
-   **Workflow:**
    1.  Reads the two aggregated files from `output/aggregated_data/`.
    2.  Has two distinct methods: one to generate a `.csv` file and another for an `.xlsx` file for each gender.
    3.  Saves the final spreadsheets into the `output/tables/` directory.

#### Table Structure

The final output files (`male_offers.csv`, `female_offers.csv`, etc.) will be structured as a matrix of ages versus insurance companies.

-   **Rows:** Each row will represent an age from 19 to 65. The first column will be the age.
-   **Columns:** The header row will contain the list of all insurance companies. The order of companies must be consistent, with "Евроинс" as the last company.
-   **Header:** `Возраст;АМТ Страхование;Абсолют Страхование;АльфаСтрахование;ВСК;Зетта Страхование;Пари;Росгосстрах;СОГАЗ;Югория;Евроинс`
-   **Cells:** Each cell will contain the price for the corresponding age and company. If no offer is available, the cell will contain `н/д`.

**Example (`female_offers.csv`):**

```
Возраст;АМТ Страхование;Абсолют Страхование;АльфаСтрахование;ВСК;Зетта Страхование;Пари;Росгосстрах;СОГАЗ;Югория;Евроинс
19;н/д;7350;7500;50000;7070;8200;9200;6030;7000;7400
20;н/д;7350;7500;6700;6880;8200;9300;6480;7200;7400
...
```

### Data Flow & Directory Structure

```
sravni/
├── quote_requests/         # Input: Contains all QuoteRequest files
│   └── request_19_male.json
│
└── output/
    ├── quote_results/      # Intermediate output from RequestOrchestrator
    │   └── request_19_male_result.json
    │
    ├── aggregated_data/    # Intermediate output from Aggregator
    │   ├── male_offers.json
    │   └── female_offers.json
    │
    └── tables/             # Final output from TableCreator
        ├── male_offers.csv
        └── male_offers.xlsx
```
