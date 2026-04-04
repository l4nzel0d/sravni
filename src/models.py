from dataclasses import dataclass

@dataclass
class QuoteRequest:
    age: int
    property_type: str
    mortgage_bank: str
    mortgage_balance: int
    insurance_type: str
    date_of_birth: str
    gender: str
    agreement_date: str | None = None


@dataclass
class QuoteOffer:
    company_name: str
    price: float