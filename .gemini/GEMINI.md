# Project: Sravni.ru Insurance Data Scraping

## Objective

The main goal of this project is to automate the process of collecting insurance rate data from the website sravni.ru.

## Manual Workflow to be Automated

1.  Navigate to the mortgage insurance page: `https://www.sravni.ru/strahovanie-ipoteki/`
2.  Fill in the form with the following parameters:
    *   **Action:** "купить полис" (Buy policy)
    *   **Property Type:** "Квартира" (Apartment)
    *   **Mortgage Bank:** "Сбербанк" (Sberbank)
    *   **Mortgage Balance:** 10,000,000
    *   **Insurance Type:** "Жизнь и здоровье" (Life and health)
    *   **Date of Birth:** Variable, to simulate ages from 19 to 65.
    *   **Gender:** "Мужской" (Male) and "Женский" (Female).
3.  Click the "показать цены" (Show prices) button.
4.  This redirects to a results page (e.g., `https://www.sravni.ru/strahovanie-ipoteki/propositions/?searchId=...`).
5.  The results page contains a list of insurance offers with their prices (e.g., "Россгосстрах": 11000, "АльфаСтрахование": 10700).

## Automation Requirements

*   A script needs to be created to programmatically send requests to the website with the specified form data.
*   The script must handle variations in age (from 19 to 65) and gender (male and female).
*   This results in a total of 94 unique combinations to be queried ( (65 - 19 + 1) * 2 = 47 * 2 = 94).
*   The insurance company names and their corresponding prices from each results page must be extracted and saved.
*   The collected data should be stored in one or more files.
*   The final deliverable will be an Excel spreadsheet generated from the scraped data.

## Project Resources

*   HTML source of relevant pages can be found in the `/page` directory.
