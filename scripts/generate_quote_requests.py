import json
import os
import shutil

REQUESTS_DIR = 'quote_requests'
AGES = range(19, 66)
GENDERS = ['Мужской', 'Женский']
CURRENT_YEAR = 2025

PROPERTY_TYPE = "Квартира"
MORTGAGE_BANK = "Сбербанк"
MORTGAGE_BALANCE = 21_488_000
INSURANCE_TYPE = "Жизнь и здоровье"

def clean_requests_directory():
    if os.path.exists(REQUESTS_DIR):
        for filename in os.listdir(REQUESTS_DIR):
            file_path = os.path.join(REQUESTS_DIR, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f'Failed to delete {file_path}. Reason: {e}')

def generate_quote_requests():
    if not os.path.exists(REQUESTS_DIR):
        os.makedirs(REQUESTS_DIR)

    for age in AGES:
        year_of_birth = CURRENT_YEAR - age
        date_of_birth = f"01.01.{year_of_birth}"

        for gender in GENDERS:
            request = {
                'property_type': PROPERTY_TYPE,
                'mortgage_bank': MORTGAGE_BANK,
                'mortgage_balance': MORTGAGE_BALANCE,
                'insurance_type': INSURANCE_TYPE,
                'date_of_birth': date_of_birth,
                'gender': gender
            }
            file_path = os.path.join(REQUESTS_DIR, f'request_{age}_{gender}.json')
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(request, f, ensure_ascii=False, indent=4)

if __name__ == '__main__':
    clean_requests_directory()
    generate_quote_requests()
    total_requests = len(list(AGES)) * len(GENDERS)
    print(f"Generated {total_requests} requests in '{REQUESTS_DIR}' directory.")