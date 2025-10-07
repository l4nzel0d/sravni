# src/orchestrator.py

import os
import json
import time
from scraper import scrape_propositions
from playwright.sync_api import sync_playwright

# --- КОНФИГУРАЦИЯ ---
MIN_AGE = 19
MAX_AGE = 65
GENDERS = {"Male": "Мужской", "Female": "Женский"} 
OUTPUT_FILE = "output/offers.json"
OUTPUT_DIR = "output"
REQUEST_DELAY = .5 
# ---------------------

def load_progress() -> dict:
    """Загружает существующие данные из JSON-файла для возобновления процесса."""
    if not os.path.exists(OUTPUT_FILE):
        return {}
    
    try:
        with open(OUTPUT_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, Exception) as e:
        print(f"ПРЕДУПРЕЖДЕНИЕ: Ошибка загрузки или файл {OUTPUT_FILE} поврежден: {e}. Начинаем с чистого листа.")
        return {}

def save_progress(data: dict):
    """Сохраняет текущий словарь данных в JSON-файл."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def main():
    print("--- Sravni.ru Scraper Orchestrator запущен ---")
    
    # 1. Загрузка прогресса
    all_results = load_progress()
    
    # 2. Создаем задачи: сначала все мужчины, потом все женщины
    all_tasks = []
    
    # Сначала все возраста для мужчин
    for age in range(MIN_AGE, MAX_AGE + 1):
        all_tasks.append({
            "key": f"Male_{age}",
            "age": age,
            "gender": GENDERS["Male"]
        })
    
    # Затем все возраста для женщин
    for age in range(MIN_AGE, MAX_AGE + 1):
        all_tasks.append({
            "key": f"Female_{age}",
            "age": age,
            "gender": GENDERS["Female"]
        })

    total_tasks = len(all_tasks)
    
    print(f"Всего задач для обработки: {total_tasks}")
    print(f"Порядок обработки: Мужчины ({MIN_AGE}-{MAX_AGE} лет) → Женщины ({MIN_AGE}-{MAX_AGE} лет)")
    
    # Инициализируем Playwright ОДИН РАЗ, оборачивая основной цикл.
    try:
        with sync_playwright() as p:
            print("Playwright контекст запущен успешно.")
            
            # 3. Итерация по задачам
            for task_index, task in enumerate(all_tasks, start=1):
                
                task_key = task['key']
                
                if task_key in all_results and all_results.get(task_key) is not None:
                    print(f"[{task_index}/{total_tasks}] Пропускаем {task_key}. Задача уже выполнена.")
                    continue
                
                # --- ВЫПОЛНЕНИЕ ЗАДАЧИ ---
                print(f"\n[{task_index}/{total_tasks}] ЗАПУСК: Пол: {task['gender']}, Возраст: {task['age']}...")
                
                try:
                    # Вызов функции-рабочего, передавая объект Playwright 'p'
                    propositions = scrape_propositions(p, task['age'], task['gender'])
                    
                    # 4. Обработка и сохранение результата
                    all_results[task_key] = propositions
                    
                    if propositions:
                        print(f"[{task_index}/{total_tasks}] УСПЕХ! Найдено {len(propositions)} предложений.")
                    else:
                        print(f"[{task_index}/{total_tasks}] ВНИМАНИЕ! Предложения не найдены или произошел сбой Playwright.")
                    
                    save_progress(all_results)
                    print(f"[{task_index}/{total_tasks}] Прогресс сохранен в {OUTPUT_FILE}.")
                        
                    # Задержка перед следующим запросом
                    time.sleep(REQUEST_DELAY) 

                except Exception as e:
                    print(f"[{task_index}/{total_tasks}] КРИТИЧЕСКАЯ ОШИБКА ВНУТРИ ЦИКЛА: {e}. Пропуск задачи и задержка.")
                    time.sleep(REQUEST_DELAY * 2) 
                    continue

    except Exception as e:
        # Обработка фатальной ошибки, если сам контекст Playwright не запустился
        print(f"\n--- ФАТАЛЬНАЯ ОШИБКА PLAYWRIGHT КОНТЕКСТА ---")
        print(f"Ошибка при запуске sync_playwright(): {e}")

    # 5. Финальное резюме
    final_completed_with_data = len([v for v in all_results.values() if v])
    print("\n--- Выполнение Дирижера завершено ---")
    print(f"Всего задач с данными: {final_completed_with_data}/{total_tasks}")
    print(f"Мужчины завершены: {len([k for k in all_results.keys() if k.startswith('Male_')])}/{(MAX_AGE - MIN_AGE + 1)}")
    print(f"Женщины завершены: {len([k for k in all_results.keys() if k.startswith('Female_')])}/{(MAX_AGE - MIN_AGE + 1)}")


if __name__ == '__main__':
    main()