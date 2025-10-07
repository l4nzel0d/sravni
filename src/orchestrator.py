import os
import json
import time
import dataclasses
from playwright.sync_api import sync_playwright
from .models import QuoteRequest
from .scraper import Scraper

# Define directories and constants
REQUESTS_DIR = "quote_requests"
RESULTS_DIR = "output/quote_results" # Renamed directory
MAX_RETRIES = 3

class RequestOrchestrator:
    """
    Orchestrates the scraping process with a retry mechanism.
    """
    def run(self, headless: bool = True):
        """
        Runs the scraping process, retrying failed requests up to MAX_RETRIES times.
        """
        print("--- Request Orchestrator Started ---")
        os.makedirs(RESULTS_DIR, exist_ok=True)

        # 1. Initial Task Discovery (run once)
        try:
            all_request_files = sorted([f for f in os.listdir(REQUESTS_DIR) if f.endswith('.json')])
            tasks_queue = []
            for filename in all_request_files:
                # Check for the result file with the new suffix
                result_filename = filename.replace('.json', '_result.json')
                result_path = os.path.join(RESULTS_DIR, result_filename)
                if not os.path.exists(result_path):
                    tasks_queue.append(filename)

        except FileNotFoundError:
            print(f"Error: Directory '{REQUESTS_DIR}' not found. Please generate requests first.")
            return

        if not tasks_queue:
            print("All requests have already been processed. Nothing to do.")
            print("--- Orchestration Finished ---")
            return

        print(f"Found {len(tasks_queue)} new or failed requests to process.")

        # 2. Retry Loop
        for i in range(MAX_RETRIES):
            run_num = i + 1
            if not tasks_queue:
                print("No more tasks to process. All tasks succeeded.")
                break

            print(f"\n--- Starting Run {run_num}/{MAX_RETRIES} ---") 
            print(f"Tasks remaining in queue: {len(tasks_queue)}")

            succeeded_this_run = []
            
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=headless)
                scraper = Scraper()

                for task_num, filename in enumerate(tasks_queue):
                    print(f"\n[{task_num + 1}/{len(tasks_queue)}] Processing: {filename}")
                    
                    try:
                        request_path = os.path.join(REQUESTS_DIR, filename)
                        with open(request_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            quote_request = QuoteRequest(**data)

                        page = browser.new_page()
                        offers = scraper.scrape_offers(page, quote_request)
                        
                        # Save result with the new suffix
                        result_filename = filename.replace('.json', '_result.json')
                        result_path = os.path.join(RESULTS_DIR, result_filename)
                        offers_as_dicts = [dataclasses.asdict(offer) for offer in offers]
                        with open(result_path, 'w', encoding='utf-8') as f:
                            json.dump(offers_as_dicts, f, ensure_ascii=False, indent=4)
                        
                        print(f"-> ✅ Success: Saved {len(offers)} offers.")
                        succeeded_this_run.append(filename)

                    except Exception as e:
                        print(f"-> ❌ ERROR: {e}")
                    finally:
                        if 'page' in locals() and not page.is_closed():
                            page.close()
                
                browser.close()

            # 3. Update queue for next run
            tasks_queue = [task for task in tasks_queue if task not in succeeded_this_run]
            
            if tasks_queue and run_num < MAX_RETRIES:
                print(f"\n--- Run {run_num} Finished. {len(tasks_queue)} tasks failed and will be retried. ---")
                time.sleep(5) # Small delay before next run

        print("\n--- Orchestration Finished ---")
        if tasks_queue:
            print("\nThe following tasks failed all retry attempts:")
            for filename in tasks_queue:
                print(f"  - {filename}")

if __name__ == "__main__":
    orchestrator = RequestOrchestrator()
    orchestrator.run(headless=False)
