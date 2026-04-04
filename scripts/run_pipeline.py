import sys
import argparse
import shutil
from pathlib import Path

import yaml

# Add the project root to the Python path to allow imports from src
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.request_orchestrator import RequestOrchestrator
from src.aggregator import Aggregator
from src.table_creator import TableCreator
from scripts.generate_quote_requests import (
    get_quote_generation_config,
    generate_quote_requests,
    clean_requests_directory,
)

CONFIG_PATH = PROJECT_ROOT / "config.yaml"
QUOTE_RESULTS_DIR = PROJECT_ROOT / "output" / "quote_results"


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def get_pipeline_config(config: dict) -> dict:
    pipeline_config = config.get("pipeline", {})

    return {
        "max_workers": pipeline_config.get("max_workers", 1),
        "headless": pipeline_config.get("headless", True),
        "clean_quote_results": pipeline_config.get("clean_quote_results", False),
    }


def clean_directory(path: Path):
    """Deletes all files and subdirectories within a given directory."""
    if not path.is_dir():
        print(f"Info: Directory '{path}' not found, nothing to clean.")
        return

    print(f"Cleaning directory: {path}")
    for item in path.iterdir():
        try:
            if item.is_file() or item.is_symlink():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
        except Exception as e:
            print(f"Failed to delete {item}. Reason: {e}")


def run_pipeline(max_workers: int, headless: bool = True, clean: bool = False):
    """
    Runs the full data scraping and processing pipeline in sequence.
    """
    config = load_config()
    quote_generation_config = get_quote_generation_config(config)

    if clean:
        clean_directory(QUOTE_RESULTS_DIR)

    print("======================================")
    print("=== STARTING FULL PIPELINE RUN ===")
    print("======================================")

    # Step 1: Generate quote request files
    print("\n--- Step 1: Generating quote requests ---")
    clean_requests_directory()
    total_requests = generate_quote_requests(quote_generation_config)
    print(f"--- Generated {total_requests} quote requests ---")

    # Step 2: Run the Orchestrator to scrape data
    print("\n--- Step 2: Running RequestOrchestrator ---")
    orchestrator = RequestOrchestrator(max_workers=max_workers)
    orchestrator.run(headless=headless)
    print("--- RequestOrchestrator Finished ---")

    # Step 3: Run the Aggregator to process results
    print("\n--- Step 3: Running Aggregator ---")
    aggregator = Aggregator()
    aggregator.run()
    print("--- Aggregator Finished ---")

    # Step 4: Run the TableCreator to generate final tables
    print("\n--- Step 4: Running TableCreator ---")
    creator = TableCreator()
    creator.run()
    print("--- TableCreator Finished ---")

    print("\n======================================")
    print("=== PIPELINE RUN COMPLETED ===")
    print("======================================")
    tables_dir = PROJECT_ROOT / "output" / "tables"
    print(f"\nFinal tables are available in: {tables_dir}")


if __name__ == "__main__":
    config = load_config()
    pipeline_config = get_pipeline_config(config)

    parser = argparse.ArgumentParser(description="Run the Sravni.ru data scraping pipeline.")

    parser.add_argument(
        "--max-workers",
        type=int,
        default=None,
        help="Override config.yaml pipeline.max_workers",
    )

    parser.add_argument(
        "--headed",
        dest="headless",
        action="store_false",
        help="Run the browser in headed mode.",
    )
    parser.add_argument(
        "--headless",
        dest="headless",
        action="store_true",
        help="Run the browser in headless mode.",
    )
    parser.set_defaults(headless=None)

    parser.add_argument(
        "--clean",
        dest="clean",
        action="store_true",
        help="Purge the output/quote_results directory before running.",
    )
    parser.add_argument(
        "--no-clean",
        dest="clean",
        action="store_false",
        help="Do not purge the output/quote_results directory before running.",
    )
    parser.set_defaults(clean=None)

    args = parser.parse_args()

    max_workers = args.max_workers if args.max_workers is not None else pipeline_config["max_workers"]
    headless = args.headless if args.headless is not None else pipeline_config["headless"]
    clean = args.clean if args.clean is not None else pipeline_config["clean_quote_results"]

    run_pipeline(max_workers=max_workers, headless=headless, clean=clean)