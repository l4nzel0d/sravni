#!/usr/bin/env python3
from playwright.sync_api import sync_playwright
import time
import os
import json # <-- Добавлен импорт для работы с JSON

def get_birthdate_from_age(age):
    # Упрощенная функция для демо-целей, чтобы не менять вручную дату
    today = datetime.date.today()
    return today.replace(year=today.year - age)

# Поскольку в вашем примере используется "01.01.2006", 
# можно удалить функцию get_birthdate_from_age и импорт datetime,
# но я оставлю их для контекста, если они использовались ранее.
import datetime 

with sync_playwright() as p:
    # Используем 'channel=True' для потенциально более быстрой инициализации
    browser = p.chromium.launch(headless=False) 
    page = browser.new_page()
    try:
        page.goto("https://www.sravni.ru/strahovanie-ipoteki/")

        # Fill out the form
        page.locator("input[name='debt']").fill("10000000")

        page.locator("input[name='productType']").click()
        page.get_by_text("Жизнь и здоровье", exact=True).click()

        # Использование вашей фиксированной даты
        page.locator("input[name='birthdate']").fill("01.01.2006") 

        page.locator("input[name='sex']").click()
        page.locator("text=Мужской").click()

        # Click the button and wait for navigation/load
        page.locator("button[data-qa='Button']:has-text('Показать цены')").click()

        # Wait for the first proposition to appear (используем ваш надежный локатор)
        page.wait_for_selector("[data-qa='Card']:has(div[title].PropositionCardDesktop_title__h0of5)", timeout=30000)

        # Scroll to the bottom of the page to load all offers
        print("Scrolling to load all offers...")
        for _ in range(5):
            page.keyboard.press("End")
            time.sleep(1)
        print("Scroll complete.")

        # -----------------------------------------------------------------
        # Scrape the data
        # ОПТИМАЛЬНЫЙ ЛОКАТОР: Ищет корневой элемент по data-qa='Card', который содержит И название, И цену.
        propositions = page.locator(
            "[data-qa='Card']:has(div[title].PropositionCardDesktop_title__h0of5):has(._1smz5ub._c4rp0r)"
        ).all()
        
        offers = []
        
        print(f"Found {len(propositions)} complete propositions.")

        for i, proposition in enumerate(propositions):
            try:
                # Извлечение данных: Название компании (используем надежный локатор [title])
                company_name = proposition.locator("div[title].PropositionCardDesktop_title__h0of5").inner_text()
                
                # Извлечение данных: Цена (используем надежный локатор цены)
                price = proposition.locator("._1smz5ub._c4rp0r").inner_text()
                
                # Очистка цены (удаляем неразрывные пробелы и символ валюты)
                cleaned_price = price.replace('\xa0', '').replace('₽', '').strip()
                
                offers.append({"company": company_name, "price": cleaned_price})
                print(f"Scraped offer {i+1}: {company_name} - {cleaned_price} ₽")
                
            except Exception as e:
                print(f"Error scraping offer {i+1}: {e}")
                pass

        # Сохранение данных в JSON
        os.makedirs("output", exist_ok=True)
        json_file_path = "output/offers.json"
        
        with open(json_file_path, "w", encoding="utf-8") as f:
            # Сохраняем с отступами для читаемости
            json.dump(offers, f, ensure_ascii=False, indent=4) 
        
        print(f"\nSuccessfully scraped {len(offers)} offers and saved to {json_file_path}")
        # -----------------------------------------------------------------

    except Exception as general_error:
        print(f"An error occurred during execution: {general_error}")

    finally:
        browser.close()