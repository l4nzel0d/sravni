from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.yaml"


def load_config() -> dict:
    """Загружает config.yaml из корня проекта."""
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def get_pipeline_config(config: dict) -> dict:
    """Возвращает настройки секции pipeline с дефолтными значениями."""
    pipeline_config = config.get("pipeline", {})

    return {
        "max_workers": pipeline_config.get("max_workers", 1),
        "headless": pipeline_config.get("headless", True),
        "clean_quote_results": pipeline_config.get("clean_quote_results", False),
        "max_retries": pipeline_config.get("max_retries", 3)
    }


def get_quote_generation_config(config: dict) -> dict:
    """Возвращает настройки секции quote_generation с валидацией."""
    quote_config = config.get("quote_generation", {})

    age_range = quote_config.get("age_range", {})
    min_age = age_range.get("min", 19)
    max_age = age_range.get("max", 65)

    if min_age > max_age:
        raise ValueError(
            f"Invalid age_range in config.yaml: min ({min_age}) cannot be greater than max ({max_age})"
        )

    genders = quote_config.get("genders", [])
    if not genders:
        raise ValueError("No genders configured in config.yaml under quote_generation.genders")

    return {
        "ages": range(min_age, max_age + 1),
        "genders": genders,
        "reference_year": quote_config.get("reference_year", 2025),
        "property_type": quote_config.get("property_type", "Квартира"),
        "mortgage_bank": quote_config.get("mortgage_bank", "Сбербанк"),
        "mortgage_balance": quote_config.get("mortgage_balance", 0),
        "insurance_type": quote_config.get("insurance_type", "Жизнь и здоровье"),
        "agreement_date": quote_config.get("agreement_date"),
    }