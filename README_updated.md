# Sravni.ru Insurance Data Scraper

Проект для автоматизации однотипной работы по сбору тарифов ипотечного страхования с сайта **sravni.ru**.

Скрипт генерирует набор входных запросов по возрастам и полу, запускает пайплайн сбора данных, агрегирует результаты и формирует итоговые таблицы в форматах **CSV** и **XLSX**.

## Возможности

- автоматическая работа через **Playwright**;
- полный пайплайн запуска из одной точки входа — `main.py`;
- конфигурация через `config.yaml`;
- генерация запросов по диапазону возрастов и списку полов;
- поддержка необязательных параметров, например `agreement_date`;
- повторяемый конвейер: генерация запросов → скрейпинг → агрегация → создание таблиц;
- итоговые данные в удобном табличном виде.

## Структура проекта

```text
sravni-scraper/
├── src/
│   ├── __init__.py
│   ├── aggregator.py               # Агрегация сырых результатов
│   ├── config.py                   # Загрузка и разбор config.yaml
│   ├── models.py                   # Модели данных
│   ├── quote_request_generator.py  # Генерация quote_requests/*.json
│   ├── request_orchestrator.py     # Оркестрация запуска запросов
│   ├── scraper.py                  # Скрейпер Sravni.ru
│   └── table_creator.py            # Генерация итоговых таблиц
├── tests/
├── config.yaml                     # Основная конфигурация проекта
├── main.py                         # Точка входа для запуска полного пайплайна
├── README.md
└── requirements.txt
```

## Как это работает

Пайплайн состоит из четырёх шагов:

1. **Генерация запросов** — модуль `src.quote_request_generator` создаёт JSON-файлы в папке `quote_requests/` на основе секции `quote_generation` из `config.yaml`.
2. **Скрейпинг** — `RequestOrchestrator` последовательно или параллельно обрабатывает подготовленные запросы и сохраняет результаты в `output/quote_results/`.
3. **Агрегация** — `Aggregator` собирает сырые результаты в более удобный промежуточный формат.
4. **Создание таблиц** — `TableCreator` строит финальные CSV/XLSX-таблицы.

## Конфигурация

Все основные параметры задаются в файле `config.yaml`.

В нём настраиваются:

- параметры запуска пайплайна;
- параметры генерации запросов;

Пример конфигурации:

[Картинка с конфигурацией](/docs/)

Пример секции `quote_generation`:

```yaml
quote_generation:
  property_type: "Квартира"
  mortgage_bank: "ВТБ"
  mortgage_balance: 10000000
  insurance_type: "Жизнь и здоровье"
  age_range:
    min: 19
    max: 65
  genders:
    - "Мужской"
    - "Женский"
  agreement_date: "12.08.2021"
```

### Необязательное поле `agreement_date`

Поле `agreement_date` используется не всегда.
Например, для некоторых банков, таких как **ВТБ**, оно может понадобиться.
Если поле не указано в `config.yaml`, оно просто не будет добавлено в JSON-запросы.

## Установка

Создай и активируй виртуальное окружение:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Установи зависимости:

```bash
python3 -m pip install -r requirements.txt
```

Установи системные зависимости Playwright:

```bash
sudo .venv/bin/playwright install-deps
```

Установи браузер Chromium для Playwright:

```bash
.venv/bin/playwright install chromium
```

## Запуск

Полный пайплайн запускается из корня проекта:

```bash
python3 main.py
```

По умолчанию используются значения из `config.yaml`.

### Полезные флаги

Запуск браузера с окном:

```bash
python3 main.py --headed
```

Принудительный запуск в headless-режиме:

```bash
python3 main.py --headless
```

Переопределение количества воркеров:

```bash
python3 main.py --max-workers 2
```

Не очищать `output/quote_results` перед запуском:

```bash
python3 main.py --no-clean
```

Очистить `output/quote_results` перед запуском:

```bash
python3 main.py --clean
```

## Что происходит при запуске `main.py`

`main.py` — это главная точка входа.

Он делает следующее:

1. читает `config.yaml` через `src/config.py`;
2. получает настройки `pipeline` и `quote_generation`;
3. создаёт JSON-запросы через `QuoteRequestGenerator`;
4. запускает `RequestOrchestrator`;
5. затем `Aggregator`;
6. затем `TableCreator`.


## Результаты

После выполнения пайплайна формируются:

- сырые результаты по каждому отдельному запросу в `output/quote_results/`;
- агрегированные по полу и возрасту JSON-данные в `output/aggregated_data/`;
- итоговые таблицы в `output/tables/`.

Ссылка на картинку с полученной таблицей:

![Картинка с итоговой таблицей](./docs/final-table.png)

