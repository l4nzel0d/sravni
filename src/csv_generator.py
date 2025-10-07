# src/csv_generator.py

import json
import csv
import os
from collections import defaultdict

def load_offers_data(json_file_path: str) -> dict:
    """Загружает данные из JSON файла."""
    if not os.path.exists(json_file_path):
        print(f"Ошибка: Файл {json_file_path} не найден")
        return {}
    
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Ошибка загрузки JSON: {e}")
        return {}

def extract_all_companies(offers_data: dict) -> list:
    """Извлекает все уникальные компании из данных."""
    companies = set()
    
    for task_key, offers in offers_data.items():
        if offers:  # Если есть предложения
            for offer in offers:
                companies.add(offer['company'])
    
    # Преобразуем в список и сортируем, чтобы Евроинс был последним
    companies_list = sorted(list(companies))
    
    # Если Евроинс есть в списке, перемещаем его в конец
    if 'Евроинс' in companies_list:
        companies_list.remove('Евроинс')
        companies_list.append('Евроинс')
    
    return companies_list

def create_gender_table(offers_data: dict, gender: str, all_companies: list, output_dir: str):
    """Создает CSV таблицу для указанного пола."""
    
    # Определяем префикс ключа в зависимости от пола
    gender_prefix = "Male" if gender == "Мужской" else "Female"
    filename = os.path.join(output_dir, f"{gender.lower()}_russian.csv")
    
    # Создаем данные для таблицы
    table_data = []
    
    # Заголовок таблицы
    header = ["Возраст"] + all_companies
    table_data.append(header)
    
    # Заполняем данные по возрастам
    for age in range(19, 66):  # от 19 до 65 включительно
        task_key = f"{gender_prefix}_{age}"
        offers = offers_data.get(task_key, [])
        
        # Создаем строку для текущего возраста
        row = [age]
        
        # Создаем словарь компания -> цена для этого возраста
        age_offers = {offer['company']: offer['price'] for offer in offers}
        
        # Заполняем цены для всех компаний
        for company in all_companies:
            price = age_offers.get(company, "н/д")  # Пустая строка если нет предложения
            row.append(price)
        
        table_data.append(row)
    
    # Сохраняем в CSV
    with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.writer(csvfile, delimiter=';')
        writer.writerows(table_data)
    
    print(f"Создан файл: {filename}")
    print(f"Размер таблицы: {len(table_data)-1} строк × {len(header)} колонок")

def main():
    # Конфигурация
    INPUT_JSON = "output/offers.json"
    OUTPUT_DIR = "output"
    
    print("=== Генератор CSV таблиц ===")
    
    # 1. Загружаем данные
    print("Загрузка данных из JSON...")
    offers_data = load_offers_data(INPUT_JSON)
    
    if not offers_data:
        print("Нет данных для обработки")
        return
    
    print(f"Загружено {len(offers_data)} записей")
    
    # 2. Создаем выходную директорию
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 3. Извлекаем все уникальные компании
    print("Анализ компаний...")
    all_companies = extract_all_companies(offers_data)
    print(f"Найдено компаний: {len(all_companies)}")
    print("Компании:", ", ".join(all_companies))
    
    # 4. Создаем таблицы для мужчин и женщин
    print("\nСоздание таблиц...")
    create_gender_table(offers_data, "Мужской", all_companies, OUTPUT_DIR)
    create_gender_table(offers_data, "Женский", all_companies, OUTPUT_DIR)
    
    # 5. Статистика
    print("\n=== Статистика ===")
    
    # Подсчет успешных записей по полу
    male_count = len([k for k in offers_data.keys() if k.startswith('Male_') and offers_data[k]])
    female_count = len([k for k in offers_data.keys() if k.startswith('Female_') and offers_data[k]])
    
    print(f"Успешных записей:")
    print(f"  Мужчины: {male_count}/47")
    print(f"  Женщины: {female_count}/47")
    print(f"  Всего: {male_count + female_count}/94")
    
    # Подсчет покрытия по компаниям
    company_coverage = defaultdict(int)
    total_ages = 94  # 47 мужчин + 47 женщин
    
    for task_key, offers in offers_data.items():
        if offers:
            for offer in offers:
                company_coverage[offer['company']] += 1
    
    print(f"\nПокрытие по компаниям (из {total_ages} возможных):")
    for company in all_companies:
        coverage = company_coverage.get(company, 0)
        percentage = (coverage / total_ages) * 100
        print(f"  {company}: {coverage} ({percentage:.1f}%)")

if __name__ == '__main__':
    main()