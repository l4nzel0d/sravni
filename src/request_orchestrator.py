import os
import json
import time
import dataclasses
import queue
import threading
from playwright.sync_api import sync_playwright
from .models import QuoteRequest
from .scraper import Scraper

# Directory paths for input and output
REQUESTS_DIR = "quote_requests"
RESULTS_DIR = "output/quote_results"

# Retry policy for handling failures
RETRY_DELAY_SECONDS = 5


class RequestOrchestrator:
    """Manages the concurrent scraping of insurance quotes.

    This class discovers quote requests, processes them in parallel using a pool
    of worker threads, and handles failures with a wave-based retry mechanism.
    """
    def __init__(self, max_workers: int = 1, max_retries = 3):
        """Initializes the RequestOrchestrator.

        Args:
            max_workers: The number of concurrent browser instances to use.
        """
        self.max_workers = max_workers
        self.max_retries = max_retries

    def _get_tasks_queue(self) -> list[str]:
        """Identifies quote requests that need to be processed.

        Scans the requests directory and returns a list of request filenames that
        do not have a corresponding result file in the output directory.

        Raises:
            FileNotFoundError: If the requests directory does not exist.

        Returns:
            A list of request filenames to be processed.
        """
        if not os.path.exists(REQUESTS_DIR):
            raise FileNotFoundError
        
        all_request_filenames = sorted([f for f in os.listdir(REQUESTS_DIR) if f.endswith('.json')])
        tasks_queue = []
        for request_filename in all_request_filenames:
            result_filename = request_filename.replace('.json', '_result.json')
            result_path = os.path.join(RESULTS_DIR, result_filename)
            if not os.path.exists(result_path):
                tasks_queue.append(request_filename)
        return tasks_queue

    def _execute_tasks(self, tasks_to_process: list[str], headless: bool) -> list[str]:
        """Executes scraping tasks using a pool of worker threads and a queue.

        Args:
            tasks_to_process: A list of request filenames to process.
            headless: Whether to run the browser in headless mode.

        Returns:
            A list of filenames for tasks that failed during execution.
        """
        task_queue = queue.Queue()
        for task in tasks_to_process:
            task_queue.put(task)

        failed_tasks = []
        lock = threading.Lock()
        threads = []

        for _ in range(self.max_workers):
            thread = threading.Thread(target=self._worker, args=(task_queue, failed_tasks, lock, headless))
            thread.start()
            threads.append(thread)

        # Block until all tasks are done
        task_queue.join()

        # Stop workers by sending a sentinel value (None)
        for _ in range(self.max_workers):
            task_queue.put(None)
        
        for thread in threads:
            thread.join()

        return failed_tasks

    def _worker(self, task_queue: queue.Queue, failed_tasks: list[str], lock: threading.Lock, headless: bool) -> None:
        """Defines the work for a single consumer thread.

        Initializes a single browser instance and continuously pulls tasks from the
        queue, processes them, and reports failures until a sentinel value (None)
        is received.

        Args:
            task_queue: The shared queue with tasks to be processed.
            failed_tasks: A shared list to store the filenames of failed tasks.
            lock: A thread lock to ensure thread-safe appends to `failed_tasks`.
            headless: Whether to run the browser in headless mode.
        """
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            scraper = Scraper()
            requests_processed = 0
            
            while True:
                request_filename = task_queue.get()
                if request_filename is None:
                    # Sentinel value received, exit the loop
                    task_queue.task_done()
                    break
                
                if requests_processed > 0 and requests_processed % 10 == 0:
                    print("Relaunching browser...")
                    browser.close()
                    browser = p.chromium.launch(headless=headless)

                page = None
                try:
                    print(f"Processing: {request_filename}")
                    page = browser.new_page(
                        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
                    )

                    request_path = os.path.join(REQUESTS_DIR, request_filename)
                    with open(request_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        quote_request = QuoteRequest(**data)
                    
                    offers = scraper.scrape_offers(page, quote_request)
                    
                    result_filename = request_filename.replace('.json', '_result.json')
                    result_path = os.path.join(RESULTS_DIR, result_filename)
                    
                    # Create the desired output structure
                    request_dict = dataclasses.asdict(quote_request)
                    offers_as_dicts = [dataclasses.asdict(offer) for offer in offers]

                    output_data = {
                        "quote_request": request_dict,
                        "offers": offers_as_dicts,
                        "offer_count": len(offers)
                    }

                    with open(result_path, 'w', encoding='utf-8') as f:
                        json.dump(output_data, f, ensure_ascii=False, indent=4)

                    print(f"-> ✅ Success: Saved {len(offers)} offers for {request_filename}.")
                    requests_processed += 1

                except Exception as e:
                    print(f"-> ❌ ERROR processing {request_filename}: {e}")
                    with lock:
                        failed_tasks.append(request_filename)
                finally:
                    if page:
                        page.close()
                    task_queue.task_done()
            
            browser.close()

    def _log_summary(self, failed_tasks: list[str]) -> None:
        """Prints a final summary of the orchestration run.

        Args:
            failed_tasks: A list of filenames that failed all retry attempts.
        """
        print("\n--- Orchestration Finished ---")
        if failed_tasks:
            print("\nThe following tasks failed all retry attempts:")
            for request_filename in failed_tasks:
                print(f"  - {request_filename}")

    def run(self, headless: bool = True) -> list[str]:
        """Runs the scraping process concurrently, with a wave-based retry mechanism.

        Args:
            headless: Whether to run the Playwright browser in headless mode.
        
        Returns:
            A list of filenames for tasks that failed all retry attempts.
        """
        print("--- Request Orchestrator Started ---")
        os.makedirs(RESULTS_DIR, exist_ok=True)

        try:
            tasks_to_process = self._get_tasks_queue()
        except FileNotFoundError:
            print(f"Error: Directory '{REQUESTS_DIR}' not found. Please generate requests first.")
            return []

        if not tasks_to_process:
            print("All requests have already been processed. Nothing to do.")
            print("--- Orchestration Finished ---")
            return []

        print(f"Found {len(tasks_to_process)} new requests to process.")

        for i in range(self.max_retries):
            run_num = i + 1
            if not tasks_to_process:
                print("All tasks succeeded.")
                break

            print(f"\n--- Starting Run {run_num}/{self.max_retries} ---")
            print(f"Tasks remaining: {len(tasks_to_process)}")

            tasks_to_process = self._execute_tasks(tasks_to_process, headless)

            if tasks_to_process and run_num < self.max_retries:
                print(f"\n--- Run {run_num} Finished. {len(tasks_to_process)} tasks failed and will be retried. ---")
                time.sleep(RETRY_DELAY_SECONDS)

        self._log_summary(tasks_to_process)
        return tasks_to_process

if __name__ == "__main__":
    orchestrator = RequestOrchestrator(max_workers=1)
    orchestrator.run(headless=False)

