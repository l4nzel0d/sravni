import sys
import os
import argparse

# Add the project root to the Python path to allow imports from src
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from src.request_orchestrator import RequestOrchestrator
from src.aggregator import Aggregator
from src.table_creator import TableCreator

def run_pipeline(headless: bool = True):
    """
    Runs the full data scraping and processing pipeline in sequence.
    """
    print("======================================")
    print("=== STARTING FULL PIPELINE RUN ===")
    print("======================================")

    # Step 1: Run the Orchestrator to scrape data
    print("\n--- Step 1: Running RequestOrchestrator ---")
    orchestrator = RequestOrchestrator()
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
    args = parser.parse_args()

    run_pipeline(headless=not args.headed)
