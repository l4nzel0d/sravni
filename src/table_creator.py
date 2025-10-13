import os
import json
import csv
import pandas as pd

# Define directories based on the project structure
AGGREGATED_DIR = "output/aggregated_data"
TABLES_DIR = "output/tables"

class TableCreator:
    """Generates final CSV and XLSX tables from aggregated data."""

    def run(self) -> None:
        """Generates all CSV and XLSX tables for both genders."""
        print("--- Table Creator Started ---")
        os.makedirs(TABLES_DIR, exist_ok=True)
        
        for gender in ["male", "female"]:
            print(f"\nProcessing tables for gender: {gender}")
            self.create_csv(gender)
            self.create_xlsx(gender)

        print("\n--- Table Creator Finished ---")

    def create_csv(self, gender: str) -> None:
        """Generates a CSV table for the given gender from aggregated data.

        Args:
            gender: The gender for which to create the table (e.g., "male").
        """
        input_path = os.path.join(AGGREGATED_DIR, f"{gender}_offers.json")
        if not os.path.exists(input_path):
            print(f"Error: Aggregated file not found at '{input_path}'")
            return

        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            company_headers = data['company_headers']
            offers_by_age = data['offers_by_age']
            min_age = data.get('min_age')
            max_age = data.get('max_age')

            if min_age is None or max_age is None:
                print(f"Warning: Age range not found in {input_path}. Skipping table creation.")
                return

        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error: Could not read or parse {input_path}. Reason: {e}")
            return

        output_path = os.path.join(TABLES_DIR, f"{gender}_offers.csv")

        with open(output_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.writer(csvfile, delimiter=';')
            
            writer.writerow(['Возраст'] + company_headers)

            for age in range(min_age, max_age + 1):
                row = [age]
                age_offers = offers_by_age.get(str(age), {})
                
                for company in company_headers:
                    price = age_offers.get(company, "н/д")
                    row.append(price)
                writer.writerow(row)
        
        print(f"Successfully created CSV table: {output_path}")

    def create_xlsx(self, gender: str) -> None:
        """Converts the CSV table to a formatted XLSX file.

        Args:
            gender: The gender for which to create the XLSX file.
        """
        csv_path = os.path.join(TABLES_DIR, f"{gender}_offers.csv")
        xlsx_path = os.path.join(TABLES_DIR, f"{gender}_offers.xlsx")

        if not os.path.exists(csv_path):
            print(f"Error: CSV file not found at '{csv_path}', cannot create XLSX.")
            return
        
        try:
            df = pd.read_csv(csv_path, sep=';', encoding='utf-8-sig')
            
            with pd.ExcelWriter(xlsx_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name=gender, index=False)
                
                # Auto-fit column width
                worksheet = writer.sheets[gender]
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            print(f"Successfully created XLSX table: {xlsx_path}")

        except Exception as e:
            print(f"Error creating XLSX file for {gender}: {e}")

if __name__ == "__main__":
    creator = TableCreator()
    creator.run()
