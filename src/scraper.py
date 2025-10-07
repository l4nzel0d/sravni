# src/scraper.py

import time
import datetime
# Удалили импорт sync_playwright. Он будет в orchestrator.py

# --- Вспомогательная функция для расчета даты рождения ---
def get_birthdate_from_age(age: int) -> str:
    """Вычисляет дату рождения для указанного возраста (на 1 января текущего года)
    и возвращает в формате ДД.ММ.ГГГГ."""
    today = datetime.date.today()
    birth_year = today.year - age
    return datetime.date(birth_year, 1, 1).strftime("%d.%m.%Y")

# Функция теперь принимает объект Playwright (p)
def scrape_propositions(p, age: int, gender: str) -> list:
    """
    Выполняет запрос на sravni.ru для указанного возраста и пола, 
    используя переданный объект Playwright.
    """
    
    offers = []
    browser = None
    
    try:
        browser = p.chromium.launch(headless=True) 
        page = browser.new_page()

        page.goto("https://www.sravni.ru/strahovanie-ipoteki/")

        # 1. Заполнение формы
        page.locator("input[name='debt']").fill("10000000")
        
        page.locator("input[name='productType']").click()
        page.get_by_text("Жизнь и здоровье", exact=True).click()

        birthdate = get_birthdate_from_age(age)
        page.locator("input[name='birthdate']").fill(birthdate) 

        page.locator("input[name='sex']").click()
        page.locator(f"text={gender}").click()

        # 2. Нажатие на кнопку
        page.locator("button[data-qa='Button']:has-text('Показать цены')").click()

        # 3. Ожидание исчезновения ProgressButton
        try:
            # Ждем когда ProgressButton появится (это означает начало загрузки)
            page.wait_for_selector(".ProgressButton_container__48Lop", timeout=10000)
            page.keyboard.press("End")
            print(f"ProgressButton появился для {gender}, возраст {age}")
            
            # Ждем когда ProgressButton полностью исчезнет
            page.wait_for_selector(".ProgressButton_container__48Lop", state="hidden", timeout=30000)
            print(f"ProgressButton исчез для {gender}, возраст {age}")
            page.keyboard.press("End")

        except Exception as e:
            print(f"Timeout waiting for ProgressButton: {e}")
            # Продолжаем выполнение, возможно предложения уже загрузились

        # 5. Сбор данных
        propositions = page.locator(
            "[data-qa='Card']:has(div[title].PropositionCardDesktop_title__h0of5):has(._1smz5ub._c4rp0r)"
        ).all()
        
        for proposition in propositions:
            try:
                company_name = proposition.locator("div[title].PropositionCardDesktop_title__h0of5").inner_text()
                price = proposition.locator("._1smz5ub._c4rp0r").inner_text()
                
                # Очистка цены
                cleaned_price = price.replace('\xa0', '').replace('₽', '').strip()
                
                offers.append({"company": company_name, "price": cleaned_price})
                
            except Exception:
                continue

        print(f"Собрано {len(offers)} предложений для {gender}, возраст {age}")
        return offers

    except Exception as e:
        print(f"Playwright ERROR for {gender}, Age {age}: {e}")
        return []

    finally:
        if browser: 
             browser.close()