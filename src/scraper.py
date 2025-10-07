# src/scraper.py

import time
import datetime
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

def get_birthdate_from_age(age: int) -> str:
    """Вычисляет дату рождения для указанного возраста (на 1 января текущего года)
    и возвращает в формате ДД.ММ.ГГГГ."""
    today = datetime.date.today()
    birth_year = today.year - age
    return datetime.date(birth_year, 1, 1).strftime("%d.%m.%Y")

def scrape_propositions(p, age: int, gender: str) -> list:
    """
    Выполняет запрос на sravni.ru для указанного возраста и пола.
    Возвращает список предложений или пустой список в случае ошибки.
    """
    
    browser = None
    try:
        browser = p.chromium.launch(headless=False) 
        page = browser.new_page()
        
        # Увеличиваем таймауты
        page.set_default_timeout(30000)
        page.set_default_navigation_timeout(30000)

        # Переходим на страницу
        page.goto("https://www.sravni.ru/strahovanie-ipoteki/", wait_until="domcontentloaded")
        
        # Ждем загрузки формы
        page.wait_for_selector("input[name='debt']", timeout=10000)

        # Заполнение формы
        page.locator("input[name='debt']").fill("10000000")
        
        page.locator("input[name='productType']").click()
        page.get_by_text("Жизнь и здоровье", exact=True).click()

        birthdate = get_birthdate_from_age(age)
        page.locator("input[name='birthdate']").fill(birthdate) 

        page.locator("input[name='sex']").click()
        page.locator(f"text={gender}").click()

        # Нажатие на кнопку
        page.locator("button[data-qa='Button']:has-text('Показать цены')").click()

        # Ожидание исчезновения ProgressButton
        try:
            page.wait_for_selector(".ProgressButton_container__48Lop", timeout=15000)
            page.wait_for_selector(".ProgressButton_container__48Lop", state="hidden", timeout=45000)
        except PlaywrightTimeoutError:
            print("    Таймаут ожидания ProgressButton, продолжаем...")

        # Дополнительная прокрутка
        for _ in range(2):
            page.keyboard.press("End")
            time.sleep(0.5)

        # Сбор данных
        offers = []
        propositions = page.locator(
            "[data-qa='Card']:has(div[title].PropositionCardDesktop_title__h0of5):has(._1smz5ub._c4rp0r)"
        ).all()
        
        for proposition in propositions:
            try:
                company_name = proposition.locator("div[title].PropositionCardDesktop_title__h0of5").inner_text()
                price = proposition.locator("._1smz5ub._c4rp0r").inner_text()
                
                cleaned_price = price.replace('\xa0', '').replace('₽', '').strip()
                offers.append({"company": company_name, "price": cleaned_price})
                
            except Exception:
                continue

        return offers

    except Exception as e:
        print(f"    Ошибка при скрапинге: {e}")
        return []

    finally:
        if browser: 
            browser.close()