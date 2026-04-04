import json
import shutil
from pathlib import Path
from datetime import date


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REQUESTS_DIR = PROJECT_ROOT / "quote_requests"


class QuoteRequestGenerator:
    """Генерирует JSON-файлы запросов для расчёта страховых котировок."""

    def __init__(self, settings: dict, requests_dir: Path | None = None) -> None:
        self.settings = settings
        self.requests_dir = requests_dir or DEFAULT_REQUESTS_DIR
        self.reference_year = date.today().year

    def clean_requests_directory(self) -> None:
        """Удаляет все ранее сгенерированные request-файлы."""
        if not self.requests_dir.exists():
            return

        for path in self.requests_dir.iterdir():
            try:
                if path.is_file() or path.is_symlink():
                    path.unlink()
                elif path.is_dir():
                    shutil.rmtree(path)
            except Exception as e:
                print(f"Failed to delete {path}. Reason: {e}")

    def generate(self) -> int:
        """
        Генерирует JSON-файлы запросов в папке quote_requests
        на основе подготовленных настроек.
        """
        self.requests_dir.mkdir(parents=True, exist_ok=True)

        total_requests = 0

        for age in self.settings["ages"]:
            for gender in self.settings["genders"]:
                request = self._build_request(age, gender)
                file_path = self._get_file_path(age, gender)

                with file_path.open("w", encoding="utf-8") as f:
                    json.dump(request, f, ensure_ascii=False, indent=4)

                total_requests += 1

        return total_requests

    def run(self, clean: bool = True) -> int:
        """Опционально очищает папку и затем генерирует request-файлы."""
        if clean:
            self.clean_requests_directory()
        return self.generate()

    def _build_request(self, age: int, gender: str) -> dict:
        """Собирает тело одного JSON-запроса."""
        year_of_birth = self.reference_year - age
        date_of_birth = f"01.01.{year_of_birth}"

        request = {
            "property_type": self.settings["property_type"],
            "mortgage_bank": self.settings["mortgage_bank"],
            "mortgage_balance": self.settings["mortgage_balance"],
            "insurance_type": self.settings["insurance_type"],
            "date_of_birth": date_of_birth,
            "age": age,
            "gender": gender,
        }

        if self.settings.get("agreement_date"):
            request["agreement_date"] = self.settings["agreement_date"]

        return request

    def _get_file_path(self, age: int, gender: str) -> Path:
        """Возвращает путь к JSON-файлу для конкретной комбинации age/gender."""
        safe_gender = gender.replace(" ", "_")
        return self.requests_dir / f"request_{age}_{safe_gender}.json"