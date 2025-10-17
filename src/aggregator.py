import os
import json
from collections import defaultdict

# Define directories based on the project structure
RAW_RESULTS_DIR = "output/quote_results" # Renamed directory
AGGREGATED_DIR = "output/aggregated_data"
CURRENT_YEAR = 2025 # The year used for age calculation

class Aggregator:
    """Aggregates raw scraper results for the TableCreator."""

    def run(self) -> None:
        """
        Reads raw results, processes them, and saves aggregated files.
        This is the main entry point for the aggregator, which finds all raw
        result files, groups them by gender, and processes each group.
        """
        print("--- Aggregator Started ---")

        os.makedirs(AGGREGATED_DIR, exist_ok=True)

        if not os.path.exists(RAW_RESULTS_DIR):
            print(f"Error: Raw results directory not found at '{RAW_RESULTS_DIR}'")
            return

        result_files = [f for f in os.listdir(RAW_RESULTS_DIR) if f.endswith('.json')]
        if not result_files:
            print("No raw result files found to aggregate.")
            return

        all_companies, male_offers_by_age, female_offers_by_age = self._get_aggregated_data(result_files)

        print(f"Found {len(all_companies)} unique companies.")

        # Prepare and save data for each gender
        self._save_gender_data("male", male_offers_by_age, all_companies)
        self._save_gender_data("female", female_offers_by_age, all_companies)

        print("--- Aggregator Finished ---")

    def _get_aggregated_data(self, result_files: list[str]) -> tuple[set[str], dict, dict]:
        """Reads all raw result files and returns aggregated data structures."""
        all_companies = set()
        male_offers_by_age = defaultdict(dict)
        female_offers_by_age = defaultdict(dict)

        print(f"Processing {len(result_files)} raw result files...")
        for filename in result_files:
            filepath = os.path.join(RAW_RESULTS_DIR, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    offers = data['offers']
                    quote_request = data['quote_request']

                    for offer in offers:
                        all_companies.add(offer['company_name'])
                        
                        dob_str = quote_request['date_of_birth']
                        birth_year = int(dob_str.split('.')[2])
                        age = CURRENT_YEAR - birth_year
                        
                        company = offer['company_name']
                        price = int(offer['price'])
                        
                        if quote_request['gender'] == 'Мужской':
                            male_offers_by_age[age][company] = price
                        else:
                            female_offers_by_age[age][company] = price
            except (json.JSONDecodeError, KeyError, IndexError, ValueError) as e:
                print(f"Warning: Could not process file {filename}. Error: {e}")
        
        return all_companies, male_offers_by_age, female_offers_by_age

    def _save_gender_data(self, gender_name: str, offers_by_age: dict, all_companies: set[str]) -> None:
        """Saves the structured data to a JSON file."""
        print(f"Processing {len(offers_by_age)} ages for gender: {gender_name}")

        # 1. Create the sorted company header as specified
        company_list = sorted(list(all_companies))
        euroins_company = "Евроинс"
        if euroins_company in company_list:
            company_list.remove(euroins_company)
            company_headers = company_list + [euroins_company]
        else:
            company_headers = company_list

        # 2. Determine min/max age
        min_age, max_age = (None, None)
        if offers_by_age:
            age_keys = [int(k) for k in offers_by_age.keys()]
            min_age = min(age_keys)
            max_age = max(age_keys)

        # 3. Add offer count to each age entry
        for age in offers_by_age:
            num_offers = len(offers_by_age[age])
            offers_by_age[age]["Кол-во предложений"] = num_offers

        aggregated_data = {
            "company_headers": company_headers,
            "min_age": min_age,
            "max_age": max_age,
            "offers_by_age": dict(sorted(offers_by_age.items()))
        }

        # 4. Save to file
        output_path = os.path.join(AGGREGATED_DIR, f"{gender_name}_offers.json")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(aggregated_data, f, ensure_ascii=False, indent=4)
        
        print(f"Successfully saved aggregated data to {output_path}")


if __name__ == "__main__":
    aggregator = Aggregator()
    aggregator.run()
