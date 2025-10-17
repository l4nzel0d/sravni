import time
import random
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from .models import QuoteRequest, QuoteOffer

class Scraper:
    """
    A stateless class to scrape insurance offers from sravni.ru.
    """

    def scrape_offers(self, page: Page, request: QuoteRequest) -> list[QuoteOffer]:
        """
        Fills the form, navigates to the offers page, and scrapes the results.

        Args:
            page: The Playwright Page to use.
            request: A QuoteRequest object containing the form data.

        Returns:
            A list of QuoteOffer objects. Returns an empty list if no offers are found.
        
        Raises:
            Exception: If an unrecoverable error occurs during scraping.
        """
        self._navigate_and_fill_form(page, request)


        # Wait for the progress bar to appear, indicating loading has started
        page.wait_for_selector(".ProgressButton_container__48Lop", timeout=7_000)
        
        if self._is_error_page(page):
            raise Exception("Error page detected during loading.")

        # Wait for the progress bar to disappear, indicating loading has finished
        page.wait_for_selector(".ProgressButton_container__48Lop", state="hidden", timeout=15_000)
        time.sleep(5)

        if self._is_error_page(page):
            raise Exception("Error page detected after loading.")

        if self._is_no_offers_page(page):
            return []

        return self._scrape_results_page(page, request)

    def _navigate_and_fill_form(self, page: Page, request: QuoteRequest):
        """Navigates to the page and fills out the form."""
        page.goto("https://www.sravni.ru/strahovanie-ipoteki/", wait_until="domcontentloaded")

        if self._is_error_page(page):
            raise Exception("Initial page is an error page.")

        page.wait_for_selector("input[name='debt']", timeout=10000)

        # --- Fill Form --- #

        # Property Type
        page.locator("input[name='habitationType']").click()
        page.locator(f"[data-qa='Dropdown']").get_by_text(request.property_type, exact=True).click()

        # Mortgage Bank
        page.get_by_label("В каком банке ипотека").click()
        page.wait_for_selector("[data-qa='Dropdown']", timeout=5000)
        page.locator(f"[data-qa='Dropdown']").get_by_text(request.mortgage_bank, exact=True).click()

        # Insurance Type
        page.locator("input[name='productType']").click()

        # The UI unpredictably shows either a dropdown or a card dialog.
        # We check for the dropdown first, and if it's not visible, we assume the card dialog is present.
        dropdown_locator = page.locator(f"[data-qa='Dropdown']").get_by_text(request.insurance_type, exact=True)
        
        # Use a short timeout to see if the dropdown appears
        try:
            dropdown_locator.wait_for(state="visible", timeout=300)
            is_dropdown_visible = True
        except PlaywrightTimeoutError:
            is_dropdown_visible = False

        if is_dropdown_visible:
            # If dropdown is visible, click the option
            dropdown_locator.click()
        else:
            # Otherwise, handle the card dialog
            card_locator = page.locator("[data-qa='Card']").filter(has=page.locator("h4").get_by_text(request.insurance_type, exact=True))
            card_locator.click()
            page.get_by_role("button", name="Выбрать").click()

        # Mortgage Balance
        page.locator("input[name='debt']").fill(str(request.mortgage_balance))

        # Agreement Date (optional)
        if request.agreement_date:
            page.locator("input[name='agreementDate']").fill(request.agreement_date)

        # Date of Birth
        page.locator("input[name='birthdate']").fill(request.date_of_birth)

        # Gender (using capitalized version)
        page.locator("input[name='sex']").click()
        page.locator(f"text={request.gender}").click()

        # Add a small random delay
        time.sleep(random.uniform(1, 3))

        # --- Submit Form --- #
        page.locator("button[data-qa='Button']:has-text('Показать цены')").click()

    def _scrape_results_page(self, page: Page, request: QuoteRequest) -> list[QuoteOffer]:
        """Waits for the results page to load and scrapes the offers."""
        offers = []
        # Reverted to legacy selectors
        propositions = page.locator(
            "[data-qa='Card']:has(div[title].PropositionCardDesktop_title__h0of5):has(._1smz5ub._c4rp0r)"
        ).all()

        for prop in propositions:
            try:
                company_name = prop.locator("div[title].PropositionCardDesktop_title__h0of5").inner_text()
                price_text = prop.locator("._1smz5ub._c4rp0r").inner_text()
                
                cleaned_price = float(price_text.replace('\xa0', '').replace('₽', '').strip())

                if company_name and cleaned_price:
                    offers.append(
                        QuoteOffer(
                            company_name=company_name,
                            price=cleaned_price
                        )
                    )
            except (ValueError, AttributeError):
                continue
        
        if not offers:
            if self._is_no_offers_page(page):
                return []

        # Add a small random delay
        time.sleep(random.uniform(.3, 1))        
        return offers

    def _is_error_page(self, page: Page) -> bool:
        """Checks if the page contains a generic error message."""
        try:
            return "что-то пошло не так" in page.inner_text("body").lower()
        except Exception:
            return False

    def _is_no_offers_page(self, page: Page) -> bool:
        """Checks if the page indicates that no offers were found."""
        try:
            no_offers_element = page.locator('[class^="NotFound_title__"]').first
            if no_offers_element.is_visible():
                return "не нашли подходящих предложений" in no_offers_element.inner_text().lower()
        except Exception:
            pass
        try:
            return "не нашли подходящих предложений" in page.inner_text("body").lower()
        except Exception:
            return False
