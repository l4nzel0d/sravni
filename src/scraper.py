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

def is_error_page(page) -> bool:
    """Проверяет, есть ли на странице сообщение об ошибке 'что-то пошло не так'."""
    try:
        page_text = page.inner_text("body").lower()
        return "что-то пошло не так" in page_text
    except:
        return False

def is_no_offers_page(page) -> bool:
    """Проверяет, есть ли на странице сообщение 'Мы не нашли подходящих предложений'."""
    try:
        # Ищем по классу (начало класса)
        no_offers_element = page.locator('[class^="NotFound_title__"]').first
        if no_offers_element.is_visible():
            no_offers_text = no_offers_element.inner_text()
            return "не нашли подходящих предложений" in no_offers_text.lower()
    except:
        pass
    
    # Дополнительная проверка по тексту на странице
    try:
        page_text = page.inner_text("body").lower()
        return "не нашли подходящих предложений" in page_text
    except:
        return False

def scrape_propositions(page, age: int, gender: str) -> list:
    """
    Выполняет запрос на sravni.ru для указанного возраста и пола.
    Возвращает:
    - список предложений если они есть
    - ["NO_OFFERS"] если нет предложений
    
    При ЛЮБОЙ ошибке выбрасывает исключение
    """
    
    # Переходим на страницу
    page.goto("https://www.sravni.ru/strahovanie-ipoteki/", wait_until="domcontentloaded")
    
    # Проверяем на ошибки ДО заполнения формы
    if is_error_page(page):
        raise Exception("Обнаружена страница с ошибкой 'что-то пошло не так'")
    
    # Ждем загрузки формы
    page.wait_for_selector("input[name='debt']", timeout=8000)

    # Устанавливаем предварительные значения формы
    # Тип недвижимости: Квартира
    page.locator("input[name='habitationType']").click()
    page.locator("[data-qa='Dropdown']").get_by_text("Квартира", exact=True).click()
    
    # Банк ипотеки
    page.get_by_label("В каком банке ипотека").click()
    
    # Ждем появления dropdown с вариантами
    page.wait_for_selector("[data-qa='Dropdown']", timeout=5000)
    
    # Выбираем банк из dropdown
    page.locator("[data-qa='Dropdown']").get_by_text("Сбербанк", exact=True).click()
    
    # Тип страхования: Жизнь и здоровье
    page.locator("input[name='productType']").click()
    page.locator("[data-qa='Dropdown']").get_by_text("Жизнь и здоровье", exact=True).click()

    page.locator("input[name='debt']").fill("10000000")

    birthdate = get_birthdate_from_age(age)
    page.locator("input[name='birthdate']").fill(birthdate)

    page.locator("input[name='sex']").click()
    page.locator(f"text={gender}").click()

    # Нажатие на кнопку
    page.locator("button[data-qa='Button']:has-text('Показать цены')").click()

    # Ожидание исчезновения ProgressButton
    page.wait_for_selector(".ProgressButton_container__48Lop", timeout=10000)
    
    # Проверяем на ошибки ВО ВРЕМЯ загрузки
    if is_error_page(page):
        raise Exception("Обнаружена страница с ошибкой 'что-то пошло не так' во время загрузки")
    
    # Ждем исчезновения ProgressButton
    page.wait_for_selector(".ProgressButton_container__48Lop", state="hidden", timeout=25000)

    # Проверяем на ошибки ПОСЛЕ загрузки
    if is_error_page(page):
        raise Exception("Обнаружена страница с ошибкой 'что-то пошло не так' после загрузки")

    # Проверяем случай "нет предложений"
    if is_no_offers_page(page):
        return ["NO_OFFERS"]

    # Сбор данных предложений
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

    if offers:
        return offers
    else:
        # Если нет предложений и нет сообщения "нет предложений" - это ошибка
        raise Exception("Не удалось собрать предложения и нет сообщения 'нет предложений'")