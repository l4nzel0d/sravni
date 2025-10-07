import pytest
from playwright.sync_api import Page
from src.models import QuoteRequest, QuoteOffer
from src.scraper import Scraper

# A sample QuoteRequest for testing.
# Using a common age and capitalized gender.
SAMPLE_REQUEST = QuoteRequest(
    property_type="Квартира",
    mortgage_bank="Сбербанк",
    mortgage_balance=10000000,
    insurance_type="Жизнь и здоровье",
    date_of_birth="01.01.1985", # Corresponds to age 40 in 2025
    gender="Мужской"
)

def test_scrape_sravni_ru(page: Page):
    """
    A simple test to run the Scraper and verify its output.
    This uses the Playwright `page` fixture provided by the pytest-playwright plugin.
    """
    scraper = Scraper()
    
    print(f"\nRunning scraper with request: {SAMPLE_REQUEST}")
    
    try:
        offers = scraper.scrape_offers(page, SAMPLE_REQUEST)
        
        print(f"Scraper returned {len(offers)} offers.")
        assert isinstance(offers, list)

        if offers:
            for i, offer in enumerate(offers):
                print(f"  Offer {i+1}: {offer.company_name} - {offer.price} RUB")
                assert isinstance(offer, QuoteOffer)
                assert isinstance(offer.company_name, str)
                assert isinstance(offer.price, float)
                assert offer.price > 0
        else:
            print("No offers were found for the given request.")

    except Exception as e:
        pytest.fail(f"Scraper raised an exception: {e}")
