import os
import json
from collections import defaultdict

# Define directories based on the project structure
RAW_RESULTS_DIR = "output/quote_results" # Renamed directory
AGGREGATED_DIR = "output/aggregated_data"
CURRENT_YEAR = 2025 # The year used for age calculation

class Aggregator:
    """
    Aggregates raw scraper results into a structured format for the TableCreator.
    """
    def run(self):
        """
        Reads raw results, processes them, and saves the aggregated files.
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

        all_offers_male = []
        all_offers_female = []
        all_companies = set()

        print(f"Processing {len(result_files)} raw result files...")
        for filename in result_files:
            filepath = os.path.join(RAW_RESULTS_DIR, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    offers = json.load(f)
                    for offer in offers:
                        all_companies.add(offer['company_name'])
                        if offer['quote_request']['gender'] == 'Мужской':
                            all_offers_male.append(offer)
                        else:
                            all_offers_female.append(offer)
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Warning: Could not process file {filename}. Error: {e}")
        
        print(f"Found {len(all_companies)} unique companies.")

        # Prepare and save data for each gender
        self._process_gender_data("male", all_offers_male, all_companies)
        self._process_gender_data("female", all_offers_female, all_companies)

        print("--- Aggregator Finished ---")

    def _process_gender_data(self, gender_name: str, offers: list, all_companies: set):
        """Groups offers by age and saves the structured data to a JSON file."""
        print(f"Processing {len(offers)} offers for gender: {gender_name}")

        # 1. Create the sorted company header as specified
        company_list = sorted(list(all_companies))
        euroins_company = "Евроинс"
        if euroins_company in company_list:
            company_list.remove(euroins_company)
            company_headers = company_list + [euroins_company]
        else:
            company_headers = company_list

        # 2. Structure offers by age
        offers_by_age = defaultdict(dict)
        for offer in offers:
            try:
                dob_str = offer['quote_request']['date_of_birth']
                birth_year = int(dob_str.split('.')[2])
                age = CURRENT_YEAR - birth_year
                
                company = offer['company_name']
                price = offer['price']
                offers_by_age[age][company] = price
            except (KeyError, IndexError, ValueError) as e:
                print(f"Warning: Could not process an offer due to malformed data: {e}")

        # 3. Combine into final structure and sort by age
        aggregated_data = {
            "company_headers": company_headers,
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
