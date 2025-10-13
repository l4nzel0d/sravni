import os
import json
import time
import shutil
import sys

# Add the project root to the Python path to allow importing from 'src'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.request_orchestrator import RequestOrchestrator

# --- Configuration ---
# The range of worker counts to test. range(1, 9) will test 1 through 8 workers.
WORKER_RANGE = range(1, 9)

# Directory where raw quote results are stored.
RESULTS_DIR = "output/quote_results"

# Directory where performance reports will be saved.
REPORTS_DIR = "output/performance_reports"

# Whether to run the browser in headless mode.
HEADLESS_MODE = True


def main():
    """Main function to run the benchmarking process."""
    print("--- Starting Request Orchestrator Benchmark ---")
    os.makedirs(REPORTS_DIR, exist_ok=True)

    for num_workers in WORKER_RANGE:
        print(f"\n--- Testing with {num_workers} worker(s) ---")

        # 1. Clean up previous results for a fresh run
        if os.path.exists(RESULTS_DIR):
            shutil.rmtree(RESULTS_DIR)
            print(f"Cleaned up directory: {RESULTS_DIR}")
        os.makedirs(RESULTS_DIR)

        # 2. Instantiate the orchestrator with the specified number of workers
        orchestrator = RequestOrchestrator(max_workers=num_workers)

        # 3. Execute the run and measure performance
        start_time = time.monotonic()
        failed_tasks = orchestrator.run(headless=HEADLESS_MODE)
        end_time = time.monotonic()

        duration_seconds = end_time - start_time
        failure_count = len(failed_tasks)

        print(f"-> Run completed in {duration_seconds:.2f} seconds.")
        print(f"-> Failed tasks: {failure_count}")

        # 4. Create the report for this specific run
        report = {
            "workers": num_workers,
            "duration_seconds": round(duration_seconds, 2),
            "failed_tasks_count": failure_count,
            "failed_tasks": sorted(failed_tasks),
        }

        # 5. Save the report to its own JSON file
        report_filename = os.path.join(REPORTS_DIR, f"{num_workers}_workers_result.json")
        with open(report_filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=4)
        
        print(f"-> Performance report saved to: {report_filename}")

    print("\n--- Benchmark Finished ---")

if __name__ == "__main__":
    main()
