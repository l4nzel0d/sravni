from dataclasses import dataclass


@dataclass
class QuoteRequest:
    property_type: str
    mortgage_bank: str
    mortgage_balance: int
    insurance_type: str
    date_of_birth: str
    gender: str


@dataclass
class QuoteOffer:
    company_name: str
    price: float
    quote_request: QuoteRequest