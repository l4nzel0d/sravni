import sys
import os
import argparse
import shutil

# Add the project root to the Python path to allow imports from src
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from src.request_orchestrator import RequestOrchestrator
from src.aggregator import Aggregator
from src.table_creator import TableCreator

QUOTE_RESULTS_DIR = "output/quote_results"

def _clean_directory(path: str):
    """Deletes all files and subdirectories within a given directory."""
    if not os.path.isdir(path):
        print(f"Info: Directory '{path}' not found, nothing to clean.")
        return
    
    print(f"Cleaning directory: {path}")
    for filename in os.listdir(path):
        file_path = os.path.join(path, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
        except Exception as e:
            print(f'Failed to delete {file_path}. Reason: {e}')

def run_pipeline(max_workers: int, headless: bool = True, clean: bool = False, ):
    """
    Runs the full data scraping and processing pipeline in sequence.
    """
    if clean:
        _clean_directory(QUOTE_RESULTS_DIR)

    print("======================================")
    print("=== STARTING FULL PIPELINE RUN ===")
    print("======================================")

    # Step 1: Run the Orchestrator to scrape data
    print("\n--- Step 1: Running RequestOrchestrator ---")
    orchestrator = RequestOrchestrator(max_workers=max_workers)
    orchestrator.run(headless=headless)
    print("--- RequestOrchestrator Finished ---")

    # Step 2: Run the Aggregator to process results
    print("\n--- Step 2: Running Aggregator ---")
    aggregator = Aggregator()
    aggregator.run()
    print("--- Aggregator Finished ---")

    # Step 3: Run the TableCreator to generate final tables
    print("\n--- Step 3: Running TableCreator ---")
    creator = TableCreator()
    creator.run()
    print("--- TableCreator Finished ---")

    print("\n======================================")
    print("=== PIPELINE RUN COMPLETED ===")
    print("======================================")
    tables_dir = os.path.join(project_root, 'output', 'tables')
    print(f"\nFinal tables are available in: {tables_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Sravni.ru data scraping pipeline.")
    parser.add_argument(
        '--headed',
        action='store_true',
        help="Run the browser in headed mode to observe the scraping process."
    )
    parser.add_argument(
        '--clean',
        action='store_true',
        help="Purge the output/quote_results directory before running."
    )
    parser.add_argument(
        '--max-workers',
        type=int,
        default=1,
        help="The number of concurrent workers for the scraper."
    )
    args = parser.parse_args()

    run_pipeline(headless=not args.headed, clean=args.clean, max_workers=args.max_workers)
