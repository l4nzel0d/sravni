#!/usr/bin/env python3
from playwright.sync_api import sync_playwright
import time
import os

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    try:
        page.goto("https://www.sravni.ru/strahovanie-ipoteki/")

        # Fill out the form
        page.locator("input[name='debt']").fill("10000000")

        page.locator("input[name='productType']").click()
        page.get_by_text("Жизнь и здоровье", exact=True).click()

        page.locator("input[name='birthdate']").fill("01.01.2006")

        page.locator("input[name='sex']").click()
        page.locator("text=Мужской").click()

        # Click the button
        page.locator("button[data-qa='Button']:has-text('Показать цены')").click()

        # Wait for the first proposition to appear
        page.wait_for_selector("div[class^='PropositionCard']:has(div[title].PropositionCardDesktop_title__h0of5)")

        # Scroll to the bottom of the page to load all offers
        for _ in range(5):
            page.keyboard.press("End")
            time.sleep(1)

        # -----------------------------------------------------------------
        # Scrape the data
        # ОПТИМАЛЬНЫЙ ЛОКАТОР: Ищет карточки, которые содержат И название, И цену.
        propositions = page.locator(
            "[data-qa='Card']:has(div[title].PropositionCardDesktop_title__h0of5):has(._1smz5ub._c4rp0r)"
        ).all()
        
        print(f"Found {len(propositions)} propositions.")
        os.makedirs("output", exist_ok=True)

        for i, proposition in enumerate(propositions):
            # Сохраняем полный outerHTML, чтобы убедиться, что это корневой элемент.
            full_html = proposition.evaluate('(element) => element.outerHTML')
            with open(f"output/proposition_{i+1}.html", "w", encoding="utf-8") as f:
                f.write(full_html)
        
        print(f"Successfully saved HTML for {len(propositions)} complete propositions to the 'output' folder.")
        # -----------------------------------------------------------------

        for i, proposition in enumerate(propositions):
            with open(f"output/proposition_{i+1}.html", "w", encoding="utf-8") as f:
                f.write(proposition.evaluate('(element) => element.outerHTML'))

    finally:
        browser.close()