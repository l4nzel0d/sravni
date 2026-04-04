import json
import shutil
from pathlib import Path

import yaml

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config.yaml"
REQUESTS_DIR = ROOT_DIR / "quote_requests"


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def get_quote_generation_config(config: dict) -> dict:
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


def clean_requests_directory() -> None:
    if REQUESTS_DIR.exists():
        for path in REQUESTS_DIR.iterdir():
            try:
                if path.is_file() or path.is_symlink():
                    path.unlink()
                elif path.is_dir():
                    shutil.rmtree(path)
            except Exception as e:
                print(f"Failed to delete {path}. Reason: {e}")


def generate_quote_requests(settings: dict) -> int:
    REQUESTS_DIR.mkdir(parents=True, exist_ok=True)

    total_requests = 0

    for age in settings["ages"]:
        year_of_birth = settings["reference_year"] - age
        date_of_birth = f"01.01.{year_of_birth}"

        for gender in settings["genders"]:
            request = {
                "property_type": settings["property_type"],
                "mortgage_bank": settings["mortgage_bank"],
                "mortgage_balance": settings["mortgage_balance"],
                "insurance_type": settings["insurance_type"],
                "date_of_birth": date_of_birth,
                "gender": gender,
            }

            if settings["agreement_date"]:
                request["agreement_date"] = settings["agreement_date"]

            safe_gender = gender.replace(" ", "_")
            file_path = REQUESTS_DIR / f"request_{age}_{safe_gender}.json"

            with file_path.open("w", encoding="utf-8") as f:
                json.dump(request, f, ensure_ascii=False, indent=4)

            total_requests += 1

    return total_requests


if __name__ == "__main__":
    config = load_config()
    settings = get_quote_generation_config(config)

    clean_requests_directory()
    total_requests = generate_quote_requests(settings)

    print(f"Generated {total_requests} requests in '{REQUESTS_DIR}' directory.")