# src/orchestrator.py

import os
import json
import time
from scraper import scrape_propositions
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# --- КОНФИГУРАЦИЯ ---
MIN_AGE = 19
MAX_AGE = 65
GENDERS = {"Male": "Мужской", "Female": "Женский"} 
OUTPUT_FILE = "output/offers.json"
OUTPUT_DIR = "output"
MAX_RETRY_PASSES = 3  # Максимальное количество повторных проходов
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

def is_task_successful(task_result) -> bool:
    """Проверяет, была ли задача успешно выполнена."""
    # Успешные случаи: есть предложения ИЛИ явное "нет предложений"
    return (task_result is not None and 
            task_result != [] and 
            (task_result == ["NO_OFFERS"] or 
             (isinstance(task_result, list) and 
              len(task_result) > 0 and 
              isinstance(task_result[0], dict))))

def get_pending_tasks(all_results: dict) -> list:
    """Возвращает список задач, которые нужно выполнить (отсутствуют или неудачные)."""
    pending_tasks = []
    
    # Сначала все возраста для мужчин
    for age in range(MIN_AGE, MAX_AGE + 1):
        task_key = f"Male_{age}"
        task_result = all_results.get(task_key)
        
        # Добавляем задачу если:
        # 1. Её нет в результатах ИЛИ
        # 2. Она есть но с пустым результатом (ошибка)
        if task_key not in all_results or not is_task_successful(task_result):
            pending_tasks.append({
                "key": task_key,
                "age": age,
                "gender": GENDERS["Male"]
            })
    
    # Затем все возраста для женщин
    for age in range(MIN_AGE, MAX_AGE + 1):
        task_key = f"Female_{age}"
        task_result = all_results.get(task_key)
        
        if task_key not in all_results or not is_task_successful(task_result):
            pending_tasks.append({
                "key": task_key,
                "age": age,
                "gender": GENDERS["Female"]
            })
    
    return pending_tasks

def get_failed_tasks(all_results: dict) -> list:
    """Возвращает список задач, которые завершились с ошибкой."""
    failed_tasks = []
    
    for task_key, result in all_results.items():
        if not is_task_successful(result):  # Неуспешная задача
            # Парсим ключ задачи
            parts = task_key.split('_')
            if len(parts) == 2:
                gender_key, age_str = parts
                try:
                    age = int(age_str)
                    gender_value = GENDERS.get(gender_key)
                    if gender_value:
                        failed_tasks.append({
                            "key": task_key,
                            "age": age,
                            "gender": gender_value
                        })
                except ValueError:
                    continue
    
    return failed_tasks

def main():
    print("--- Sravni.ru Scraper Orchestrator запущен ---")
    
    # 1. Загрузка прогресса
    all_results = load_progress()
    
    # 2. Получаем задачи, которые нужно выполнить (включая неудачные)
    all_tasks = get_pending_tasks(all_results)

    # 3. Основной проход
    current_pass = 1
    total_passes = MAX_RETRY_PASSES
    
    while current_pass <= total_passes and all_tasks:
        print(f"\n{'='*60}")
        if current_pass == 1:
            print(f"ПРОХОД {current_pass}/{total_passes}")
        else:
            print(f"ПОВТОРНЫЙ ПРОХОД {current_pass}/{total_passes}")
        
        # Статистика по задачам
        total_tasks = len(all_tasks)
        new_tasks = len([t for t in all_tasks if t["key"] not in all_results])
        retry_tasks = len([t for t in all_tasks if t["key"] in all_results])
        
        print(f"Всего задач: {total_tasks} (новых: {new_tasks}, повторных: {retry_tasks})")
        print(f"{'='*60}")
        
        tasks_to_remove = []
        
        try:
            with sync_playwright() as p:
                print("Playwright контекст запущен успешно.")
                
                # ЗАПУСКАЕМ БРАУЗЕР
                browser = p.chromium.launch(headless=False)
                
                try:
                    for task_index, task in enumerate(all_tasks, start=1):
                        task_key = task['key']
                        
                        # СОЗДАЕМ НОВЫЙ КОНТЕКСТ ДЛЯ КАЖДОЙ ЗАДАЧИ (ИНКОГНИТО РЕЖИМ)
                        context = browser.new_context()
                        page = context.new_page()
                        page.set_default_timeout(20000)
                        page.set_default_navigation_timeout(20000)
                        
                        # Проверяем статус задачи для информационного сообщения
                        existing_result = all_results.get(task_key)
                        task_status = "ПОВТОР" if existing_result is not None else "НОВАЯ"
                        
                        print(f"\n[{task_index}/{len(all_tasks)}] [{task_status}] Запуск: Пол: {task['gender']}, Возраст: {task['age']}...")
                        
                        try:
                            propositions = scrape_propositions(page, task['age'], task['gender'])
                            
                            # Всегда сохраняем результат (перезаписываем)
                            all_results[task_key] = propositions
                            
                            # Определяем статус задачи
                            if propositions == ["NO_OFFERS"]:
                                print(f"✅ УСПЕХ! Нет подходящих предложений.")
                                tasks_to_remove.append(task)
                                
                            elif propositions and isinstance(propositions[0], dict):
                                print(f"✅ УСПЕХ! Найдено {len(propositions)} предложений.")
                                tasks_to_remove.append(task)
                            
                            save_progress(all_results)
                            print(f"💾 Прогресс сохранен.")
                                
                        except Exception as e:
                            print(f"❌ ОШИБКА: {e}")
                            # При ошибке просто продолжаем (контекст уже изолирован)
                            continue
                        finally:
                            # ВАЖНО: закрываем контекст после каждой задачи
                            context.close()
                
                finally:
                    # Закрываем браузер после всех задач
                    browser.close()
                    
        except Exception as e:
            print(f"\n--- ФАТАЛЬНАЯ ОШИБКА PLAYWRIGHT КОНТЕКСТА ---")
            print(f"Ошибка: {e}")

        # Удаляем успешно выполненные задачи из очереди
        for task in tasks_to_remove:
            if task in all_tasks:
                all_tasks.remove(task)
        
        # Подготовка к следующему проходу
        if all_tasks and current_pass < total_passes:
            print(f"\n🔄 Осталось {len(all_tasks)} задач. Подготовка к следующему проходу...")
            time.sleep(5)  # Небольшая пауза между проходами
        
        current_pass += 1

    # 4. Финальная статистика
    print(f"\n{'='*60}")
    print("--- ВЫПОЛНЕНИЕ ЗАВЕРШЕНО ---")
    
    successful_tasks = len([v for v in all_results.values() if is_task_successful(v)])
    total_possible_tasks = (MAX_AGE - MIN_AGE + 1) * len(GENDERS)
    failed_tasks = total_possible_tasks - successful_tasks
    
    # Подсчет по типам результатов
    offers_count = len([v for v in all_results.values() if v and isinstance(v[0], dict)])
    no_offers_count = len([v for v in all_results.values() if v == ["NO_OFFERS"]])
    
    print(f"✅ Успешно выполнено: {successful_tasks}/{total_possible_tasks}")
    print(f"   📊 С предложениями: {offers_count}")
    print(f"   📭 Без предложений: {no_offers_count}")
    print(f"❌ Не удалось получить данные: {failed_tasks}")
    
    if failed_tasks > 0:
        failed_list = get_failed_tasks(all_results)
        print(f"\n📋 Неудачные задачи:")
        for task in failed_list:
            print(f"   - {task['gender']}, возраст {task['age']}")
        
        print(f"\n💡 Совет: Запустите программу снова для повторной попытки")


if __name__ == '__main__':
    main()